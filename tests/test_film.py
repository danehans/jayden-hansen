"""Render the public film room and verify its curated, accessible embeds."""
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'AmFFH634R0Y': 'Frosh 2025 Highlights',
    'MrZAqJYsIb0': 'Frosh 2025 Highlights (Trailer)',
    'RQ2u8m8uJD4': 'Frosh 2025 Highlights (Extended Cut)',
    '1ll8VohsJt0': '14U Pop Warner Highlights',
    'G1CWwR4m6bY': '13U Pop Warner Highlights',
    'mALJq2VQd-w': '12U Pop Warner Football Highlights',
    'K9Zqi-u4o84': 'Jr Pee Wee Pop Warner Highlights',
    '-N4-k4QG1uw': '7th grade 4 Vert Football Highlights',
    '-khi12hyZlo': '6th Grade 4 Vert Highlights',
    'cxPkzyUgZhU': '5th Grade 4-Vert Highlights',
}


class Embeds(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'iframe':
            self.frames.append(attrs)
        if tag == 'a':
            self.links.append(attrs.get('href'))


class FilmRoom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        subprocess.run(['hugo', '--source', str(ROOT / 'site'),
                        '--destination', cls.temp.name,
                        '--baseURL', 'https://sonof.daneyon.com/',
                        '--panicOnWarning'], check=True, capture_output=True, text=True)
        cls.html = (Path(cls.temp.name) / 'film/index.html').read_text()
        cls.page = Embeds()
        cls.page.feed(cls.html)

    def test_all_curated_videos_render_once(self):
        actual = {urlparse(frame['src']).path.split('/')[-1]: frame['title']
                  for frame in self.page.frames}
        self.assertEqual(actual, EXPECTED)
        self.assertEqual(len(self.page.frames), len(EXPECTED))
        self.assertNotIn('No public reels have been added yet', self.html)

    def test_players_are_private_mode_lazy_and_accessible(self):
        for frame in self.page.frames:
            url = urlparse(frame['src'])
            self.assertEqual(url.scheme, 'https')
            self.assertEqual(url.netloc, 'www.youtube-nocookie.com')
            self.assertEqual(url.query, '')  # No autoplay or unrelated playlist.
            self.assertEqual(frame['loading'], 'lazy')
            self.assertEqual(frame['referrerpolicy'], 'strict-origin-when-cross-origin')
            self.assertIn('allowfullscreen', frame)

    def test_each_video_has_a_direct_youtube_fallback(self):
        for video_id in EXPECTED:
            self.assertIn(f'https://www.youtube.com/watch?v={video_id}', self.page.links)

    def test_collection_navigation_matches_headings(self):
        for anchor in ('2025-freshman-highlights', 'pop-warner-archive', '4-vert-archive'):
            self.assertIn(f'#{anchor}', self.page.links)
            self.assertIn(f'id="{anchor}"', self.html)

    def test_private_portal_is_an_external_link_only(self):
        self.assertIn('https://jayden-hansen-reports.danehans.workers.dev/login', self.page.links)
        self.assertNotIn('CONFIDENTIAL_TESORO_REPORT', self.html)
        self.assertNotIn('AUTH_PASSWORD_SHA256', self.html)
