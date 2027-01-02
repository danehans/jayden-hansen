"""Check photo placement, historical context, responsive assets and privacy."""
import struct
import subprocess
import tempfile
import tomllib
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
        self.icons = []
        self.meta = {}
        self.figures = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'img':
            self.images.append(attrs)
        elif tag == 'a':
            self.links.append(attrs.get('href', ''))
        elif tag == 'link' and attrs.get('rel') in ('icon', 'apple-touch-icon'):
            self.icons.append((attrs['rel'], attrs['href'], attrs.get('sizes')))
        elif tag == 'meta':
            self.meta[attrs.get('property', attrs.get('name'))] = attrs.get('content')
        elif tag == 'figure':
            self.figures += 1


class SeasonPhotos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.output = Path(cls.temp.name)
        subprocess.run(['hugo', '--source', str(ROOT / 'site'), '--destination', cls.temp.name,
                        '--baseURL', 'https://www.jayden-hansen.com/', '--panicOnWarning'],
                       check=True, capture_output=True, text=True)
        cls.html = {route: (cls.output / route / 'index.html').read_text()
                    for route in ('', 'recruiting', 'seasons/2025', 'seasons/2026', 'seasons',
                                  'film', 'contact', 'reports')}
        cls.pages = {route: Page(html) for route, html in cls.html.items()}

    def test_site_icons_are_available_on_every_page(self):
        icons = [
            ('icon', '/favicon.ico', '16x16 32x32 48x48'),
            ('icon', '/favicon.svg', 'any'),
            ('apple-touch-icon', '/apple-touch-icon.png', '180x180'),
        ]
        for path in self.output.rglob('*.html'):
            self.assertEqual(Page(path.read_text()).icons, icons, str(path))
        for _, href, _ in icons:
            self.assertTrue((self.output / href.lstrip('/')).is_file(), href)

    def test_social_links_in_footer_and_recruiting_contact(self):
        accounts = {
            'Instagram @jayden.hansen.2': 'https://www.instagram.com/jayden.hansen.2',
            'X @JaydenHansen_': 'https://x.com/JaydenHansen_',
            'YouTube @jaydenmateohansen': 'https://www.youtube.com/@jaydenmateohansen/videos',
        }
        for path in self.output.rglob('*.html'):
            footer = path.read_text().partition('<footer')[2]
            links = Page(footer).links
            for label, url in accounts.items():
                self.assertEqual(links.count(url), 1, str(path))
                self.assertIn(f'aria-label="{label}"', footer, str(path))
        contact = self.html['contact'].partition('</main>')[0]
        self.assertLess(contact.index('mailto:'), contact.index('id="follow-jayden"'))
        for label, url in accounts.items():
            self.assertIn(url, Page(contact).links)
            self.assertIn(label.split(' ')[1], contact)
        self.assertIn(accounts['YouTube @jaydenmateohansen'],
                      Page(self.html['film'].partition('</main>')[0]).links)

    def test_featured_x_posts_are_optional_and_only_on_contact(self):
        for path in self.output.rglob('*.html'):
            html = path.read_text()
            self.assertNotIn('platform.twitter.com', html, str(path))
            self.assertNotIn('syndication.twitter.com', html, str(path))
            if path != self.output / 'contact/index.html':
                self.assertNotIn('/js/x-feed.', html, str(path))
                self.assertNotIn('data-post-id=', html, str(path))
        contact = self.html['contact']
        self.assertLess(contact.index('id="follow-jayden"'), contact.index('id="latest-from-x"'))
        section = contact.split('id="latest-from-x"')[1].split('id="about-this-site"')[0]
        self.assertIn('https://x.com/JaydenHansen_', Page(section).links)
        self.assertIn('hidden aria-expanded="false"', section)
        self.assertIn('role="status"', section)
        self.assertNotIn('x-timeline', section)
        self.assertIn('/js/x-feed.', section)
        self.assertNotIn('<iframe', section)

    def test_featured_x_posts_have_direct_and_local_fallbacks(self):
        front = (ROOT / 'site/content/contact/index.md').read_text().split('+++')[1]
        params = tomllib.loads(front)['params']
        posts = params['x_posts']
        self.assertTrue(posts)
        self.assertEqual(len({post['id'] for post in posts}), len(posts))
        html = self.html['contact'].split('id="latest-from-x"')[1].split('id="about-this-site"')[0]
        self.assertIn('Featured on X', html)
        articles = html.split('<article>')[1:]
        self.assertEqual(len(articles), len(posts))
        for post, article in zip(posts, articles):
            post_id = post['id']
            self.assertRegex(post_id, r'^[0-9]{1,20}$')
            self.assertIn(f'id="post-{post_id}" data-post-id="{post_id}" hidden', article)
            self.assertIn(f'datetime="{post["date"]}"', article)
            links = Page(article.split('</article>')[0]).links
            self.assertIn(f'https://x.com/{params["social"]["x"]}/status/{post_id}', links)
            self.assertRegex(post['link'], r'^/[^/]')
            self.assertIn(post['link'], links)

    def test_homepage_leads_with_throw_and_sophomore_identity(self):
        images = self.pages[''].images
        self.assertIn('varsity-2009', images[0]['src'])
        self.assertEqual(images[0]['fetchpriority'], 'high')
        self.assertEqual(images[0]['loading'], 'eager')
        self.assertIn('Frosh team · #2', self.html[''])
        self.assertIn('Sophomore · Varsity quarterback · #17', self.html[''])
        self.assertIn('varsity-1785', self.pages['recruiting'].images[0]['src'])
        self.assertIn('varsity-1835', self.pages['film'].images[0]['src'])
        self.assertIn('varsity-1987', self.pages['seasons'].images[0]['src'])

    def test_approved_measurements_and_quarterback_role(self):
        for route in ('', 'recruiting'):
            for text in ('<dt>Height</dt><dd>6′4″</dd>', '<dt>Weight</dt><dd>185 lbs</dd>',
                         'Tesoro High School varsity quarterback', 'Sophomore', '#17'):
                self.assertIn(text, self.html[route])
            self.assertNotIn('measurements, testing results', self.html[route])
        for route, html in self.html.items():
            self.assertNotRegex(html.lower(), r'\b(?:starting (?:varsity |at )?quarterback|varsity starter)\b', route)

    def test_sophomore_gallery_includes_all_sixteen_photographs(self):
        numbers = [1727, 1756, 1761, 1785, 1798, 1812, 1827, 1835,
                   1900, 1933, 1969, 1974, 1987, 2006, 2009, 2014]
        page = self.pages['seasons/2026']
        self.assertEqual(len(page.images), 16)
        for route in ('', 'seasons/2026'):
            self.assertIn('<details', self.html[route])
            self.assertIn('<dialog', self.html[route])
            for number in numbers:
                self.assertTrue(any(f'varsity-{number}_' in link
                                    for link in self.pages[route].links))

    def test_elite_11_photo_illustrates_the_challenge_win_only(self):
        html = self.html['recruiting']
        training = html.split('id="training-and-athletic-background"')[1].split('id="coaching-contacts"')[0]
        figure = training.split('<figure class="training-photo">')[1].split('</figure>')[0]
        photo, = Page(figure).images
        self.assertIn('elite-11-rail-shot', photo['src'])
        self.assertIn('Jayden Hansen', photo['alt'])
        self.assertIn('/film/#elite-11', Page(figure).links)
        self.assertIn('invitation-only', figure)
        self.assertIn('https://www.elite11.com/', Page(figure).links)
        self.assertIn('I won the <strong>Rail Shot Challenge</strong>', figure)
        for route, page in self.pages.items():
            camp = [image for image in page.images if 'elite-11-rail-shot' in image['src']]
            self.assertEqual(len(camp), int(route == 'recruiting'), route)

    def test_gallery_contains_all_ten_distinct_photos(self):
        page = self.pages['seasons/2025']
        self.assertEqual(page.figures, 10)
        self.assertEqual(len(page.images), 10)
        self.assertEqual(len({image['src'] for image in page.images}), 10)
        for number in range(1, 11):
            self.assertTrue(any(f'freshman-{number:02}' in image['src'] for image in page.images))
        self.assertIn('<details', self.html['seasons/2025'])
        self.assertEqual(self.html['seasons/2025'].count('2025 freshman season · #2'), 10)

    def test_freshman_cover_and_share_preview(self):
        self.assertIn('data-season="2025" href="/seasons/2025/"', self.html['seasons'])
        meta = self.pages['seasons/2025'].meta
        self.assertEqual((meta['og:image:width'], meta['og:image:height']), ('660', '346'))
        self.assertEqual(self.pages['seasons/2025'].images[0]['height'], '1280')

    def test_photos_are_accessible_responsive_and_do_not_upscale(self):
        for route, page in self.pages.items():
            for image in page.images:
                freshman = 'freshman-' in image['src']
                self.assertIn('2025' if freshman else '2026', image['alt'])
                self.assertTrue(image['sizes'])
                width = int(image['width'])
                if freshman:
                    self.assertGreater(int(image['height']), width)
                    self.assertLessEqual(width, 717)
                elif 'elite-11-rail-shot' in image['src']:
                    self.assertEqual((width, int(image['height'])), (720, 576))
                else:
                    self.assertIn((width, int(image['height'])), ((720, 1280), (1280, 720)))
                if route or image is not page.images[0]:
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
        for route, photo in [('', 'jayden-hansen-qb17.jpg'), ('recruiting', 'varsity-1785'),
                             ('film', 'varsity-1835'), ('seasons/2026', 'varsity-1987'),
                             ('seasons/2025', 'freshman-08')]:
            meta = self.pages[route].meta
            self.assertIn(photo, meta['og:image'])
            self.assertEqual(meta['twitter:image'], meta['og:image'])
            self.assertIn('2025' if route == 'seasons/2025' else '2026', meta['og:image:alt'])
            self.assertEqual(urlsplit(meta['og:image']).netloc, 'www.jayden-hansen.com')
            self.assertTrue((self.output / urlsplit(meta['og:image']).path.lstrip('/')).is_file())

    def test_original_and_display_assets_have_no_embedded_metadata(self):
        originals = list((ROOT / 'site/assets/photos/2025').glob('*.webp'))
        self.assertEqual(len(originals), 10)
        self.assertFalse(list((ROOT / 'site/assets/photos/2025').glob('*.jpg')))
        current = list((ROOT / 'site/assets/photos/2026').glob('*.webp'))
        self.assertEqual(len(current), 16)
        training = list((ROOT / 'site/assets/photos/2026/training').glob('*.webp'))
        self.assertEqual({p.name for p in training},
                         {'elite-11-rail-shot.webp', 'elite-11-throw.webp'})
        for path in originals + current + training + list((self.output / 'photos').rglob('*.webp')):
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

    def test_private_portal_is_a_login_link_only(self):
        login = 'https://jayden-hansen-reports.danehans.workers.dev/login'
        for route, html in self.html.items():
            self.assertIn(login, self.pages[route].links)
            portal_links = [url for url in self.pages[route].links if 'workers.dev' in url]
            self.assertTrue(all(url == login for url in portal_links))
            self.assertNotIn('CONFIDENTIAL_TESORO_REPORT', html)
            self.assertNotIn('AUTH_PASSWORD_SHA256', html)
            self.assertNotIn('SESSION_SECRET', html)
        self.assertIn('A separate username and password are required', self.html['reports'])

    def test_personal_copy_uses_first_person(self):
        for route, text in {
            '': 'my goal is to play quarterback at the Division I level',
            'recruiting': 'I grew as a quarterback and a leader',
            'contact': 'contact me or my dad, Daneyon',
            'film': 'Watch my sophomore varsity highlights',
            'seasons': 'I moved up to varsity and wore #17',
            'seasons/2025': 'I wore <strong>#2</strong>',
            'seasons/2026': 'I wore <strong>#17</strong>',
        }.items():
            self.assertIn(text, self.html[route], route)
        self.assertNotIn('In my words', self.html['recruiting'])
        self.assertIn('id="in-my-words"', self.html['recruiting'])
        self.assertEqual(self.html[''].count('Division I level'), 1)

    def test_recruiting_overview_has_approved_identity_and_training(self):
        html = self.html['recruiting']
        for text in ('Class of 2029', 'Graduation class', 'Throwing hand',
                     '<dd>Right</dd>', 'speed, quickness and pocket presence',
                     'Dan Selway', 'Ryan Porter', '<a href="https://qbsummit.com/">Jordan Palmer’s QB Summit</a>',
                     'club basketball and baseball'):
            self.assertIn(text, html)
        self.assertNotIn('Training participation is shared', html)
        self.assertIn('CLASS OF 2029', self.html[''])
        for route in ('', 'recruiting'):
            meta = self.pages[route].meta
            self.assertIn('Class of 2029', meta['og:description'])
            self.assertEqual(meta['og:description'], meta['twitter:description'])

    def test_recruiting_page_links_to_existing_reels_without_duplicate_embeds(self):
        for route in ('recruiting', 'contact', 'seasons/2026'):
            self.assertIn('/film/#2026-varsity-highlights', self.pages[route].links)
        for route in ('', 'recruiting', 'contact', 'seasons/2026'):
            self.assertNotIn('/film/#2025-freshman-highlights', self.pages[route].links)
        self.assertIn('/film/#extended-cut', self.pages['recruiting'].links)
        self.assertIn('/film/#full-edition', self.pages['recruiting'].links)
        self.assertNotIn('<iframe', self.html['recruiting'])
        self.assertIn('/recruiting/', self.pages['film'].links)

    def test_only_approved_emails_appear_on_each_contact_list(self):
        self.assertIn('/recruiting/#coaching-contacts', self.pages['contact'].links)
        self.assertIn('/contact/#recruiting-inquiries', self.pages['recruiting'].links)
        self.assertIn('#coaching-contacts', self.pages['recruiting'].links)
        self.assertIn('<h2 id="coaching-contacts">Coaching Contacts</h2>', self.html['recruiting'])
        self.assertIn('<h2 id="recruiting-inquiries">Recruiting inquiries</h2>', self.html['contact'])
        approved = {
            'recruiting/index.html': ['eebucher@capousd.org', 'mezangl@capousd.org',
                                      'dan.selway@gmail.com'],
            'contact/index.html': ['jaydenmateohansen@gmail.com', 'daneyonhansen@gmail.com'],
        }
        for path in self.output.rglob('*.html'):
            html = path.read_text()
            links = Page(html).links
            emails = [link for link in links if link.lower().startswith('mailto:')]
            expected = approved.get(path.relative_to(self.output).as_posix(), [])
            self.assertEqual(emails, ['mailto:' + email for email in expected], str(path))
            for email in expected:
                self.assertIn(f'href="mailto:{email}">{email}</a>', html)
        for path in self.output.rglob('*.xml'):
            for email in approved['contact/index.html']:
                self.assertNotIn(email, path.read_text(), str(path))

    def test_unconfirmed_metrics_and_account_contacts_are_not_published(self):
        for html in self.html.values():
            for withheld in ('175 lb', '3.4/4.0', '4.95', '165 lb', 'tel:'):
                self.assertNotIn(withheld, html)
        self.assertIn('weekly coaching reports', self.html['recruiting'])
        self.assertIn('remain private', self.html['recruiting'])

    def test_youth_seasons_use_profile_context_not_upload_dates(self):
        self.assertIn('2024 season, as identified', self.html['film'])
        self.assertIn('2023 season, as identified', self.html['film'])

    def test_ncsa_profile_is_separate_from_direct_inquiries(self):
        url = 'https://recruit-match.ncsasports.org/clientrms/athlete_profiles/16160133'
        for route in ('', 'recruiting'):
            self.assertEqual(self.pages[route].links.count(url), 1)
            self.assertNotIn('<iframe', self.html[route])
            self.assertNotIn('sharing link is awaiting confirmation', self.html[route])
        self.assertIn('View NCSA Profile', self.html['recruiting'])
        self.assertNotIn('ncsasports.org', self.html['contact'])
