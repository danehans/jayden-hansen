"""Check photo placement, historical context, responsive assets and privacy."""
import struct
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.images = []
        self.links = []
        self.meta = {}
        self.figures = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'img':
            self.images.append(attrs)
        elif tag == 'a':
            self.links.append(attrs.get('href', ''))
        elif tag == 'meta':
            self.meta[attrs.get('property', attrs.get('name'))] = attrs.get('content')
        elif tag == 'figure':
            self.figures += 1


class FreshmanPhotos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.output = Path(cls.temp.name)
        subprocess.run(['hugo', '--source', str(ROOT / 'site'), '--destination', cls.temp.name,
                        '--baseURL', 'https://sonof.daneyon.com/', '--panicOnWarning'],
                       check=True, capture_output=True, text=True)
        cls.html = {route: (cls.output / route / 'index.html').read_text()
                    for route in ('', 'recruiting', 'seasons/2025', 'film')}
        cls.pages = {route: Page(html) for route, html in cls.html.items()}

    def test_homepage_leads_with_photo_eight_and_historical_caption(self):
        images = self.pages[''].images
        self.assertEqual(len(images), 1)
        self.assertIn('freshman-08', images[0]['src'])
        self.assertEqual(images[0]['fetchpriority'], 'high')
        self.assertEqual(images[0]['loading'], 'eager')
        self.assertIn('2025 freshman season · #2', self.html[''])
        self.assertIn('Current jersey: #17', self.html[''])
        self.assertNotIn('class="number-panel"', self.html[''])

    def test_profile_uses_photo_five_without_changing_current_identity(self):
        self.assertIn('freshman-05', self.pages['recruiting'].images[0]['src'])
        self.assertIn('2025 freshman season · #2', self.html['recruiting'])
        self.assertIn('Quarterback. Number 17.', self.html['recruiting'])

    def test_gallery_contains_all_ten_distinct_photos(self):
        page = self.pages['seasons/2025']
        self.assertEqual(page.figures, 10)
        self.assertEqual(len(page.images), 10)
        self.assertEqual(len({image['src'] for image in page.images}), 10)
        for number in range(1, 11):
            self.assertTrue(any(f'freshman-{number:02}' in image['src'] for image in page.images))
        self.assertIn('<details', self.html['seasons/2025'])
        self.assertEqual(self.html['seasons/2025'].count('2025 freshman season · #2'), 10)

    def test_photos_are_accessible_responsive_and_do_not_upscale(self):
        for route, page in self.pages.items():
            for image in page.images:
                self.assertIn('2025', image['alt'])
                self.assertTrue(image['sizes'])
                width = int(image['width'])
                self.assertGreater(int(image['height']), width)
                self.assertLessEqual(width, 717)
                if route:
                    self.assertEqual(image['loading'], 'lazy')
                variants = image['srcset'].split(',')
                self.assertEqual(len(variants), 3)
                for variant in variants:
                    url, descriptor = variant.strip().split()
                    self.assertLessEqual(int(descriptor[:-1]), width)
                    self.assertTrue((self.output / url.lstrip('/')).is_file())

    def test_gallery_and_highlights_link_to_each_other(self):
        self.assertIn('/film/#2025-freshman-highlights', self.pages['seasons/2025'].links)
        for route in ('', 'film', 'recruiting'):
            self.assertIn('/seasons/2025/', self.pages[route].links)
        self.assertIn('id="2025-freshman-highlights"', self.html['film'])

    def test_social_images_match_profile_and_gallery(self):
        self.assertEqual(self.pages[''].meta['og:image'], 'https://sonof.daneyon.com/og.png')
        for route, number in [('recruiting', 5), ('seasons/2025', 8)]:
            meta = self.pages[route].meta
            self.assertIn(f'freshman-{number:02}', meta['og:image'])
            self.assertEqual(meta['twitter:image'], meta['og:image'])
            self.assertIn('2025', meta['og:image:alt'])
            self.assertEqual(urlsplit(meta['og:image']).netloc, 'sonof.daneyon.com')
            self.assertTrue((self.output / urlsplit(meta['og:image']).path.lstrip('/')).is_file())

    def test_original_and_display_assets_have_no_embedded_metadata(self):
        originals = list((ROOT / 'site/assets/photos/2025').glob('*.webp'))
        self.assertEqual(len(originals), 10)
        self.assertFalse(list((ROOT / 'site/assets/photos/2025').glob('*.jpg')))
        for path in originals + list((self.output / 'photos/2025').glob('*.webp')):
            data = path.read_bytes()
            self.assertEqual(data[:4], b'RIFF')
            self.assertEqual(data[8:12], b'WEBP')
            offset = 12
            while offset + 8 <= len(data):
                kind = data[offset:offset + 4]
                size = struct.unpack('<I', data[offset + 4:offset + 8])[0]
                self.assertNotIn(kind, (b'EXIF', b'XMP ', b'ICCP'), str(path))
                offset += 8 + size + size % 2
            self.assertEqual(offset, len(data))

    def test_no_unfinished_private_portal_link_is_published(self):
        for html in self.html.values():
            self.assertNotIn('jayden-hansen-reports.danehans.workers.dev', html)
            self.assertNotIn('CONFIDENTIAL_TESORO_REPORT', html)
