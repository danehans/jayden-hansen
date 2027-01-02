"""Render the public film room and verify its curated, accessible embeds."""
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    '0H-bRKCNFqk': 'Tesoro Varsity 2026 Highlights (Condensed Edition)',
    'b8tn8E9kWqo': 'Tesoro Varsity 2026 Highlights',
    'dawnHi-30D4': 'Tesoro Varsity 2026 Highlights Extended Cut',
    'YNFlk-Kuc30': 'Jayden Hansen | 2029 QB | Elite 11 Los Angeles 2026 | Tesoro High School',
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
                        '--baseURL', 'https://www.jayden-hansen.com/',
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
            if url.path == '/embed/YNFlk-Kuc30':
                self.assertEqual(parse_qs(url.query), {
                    'playsinline': ['1'], 'enablejsapi': ['1'],
                    'origin': ['https://www.jayden-hansen.com'],
                })
            else:
                self.assertEqual(url.query, '')  # No autoplay or unrelated playlist.
            self.assertEqual(frame['loading'], 'lazy')
            self.assertEqual(frame['referrerpolicy'], 'strict-origin-when-cross-origin')
            self.assertIn('allowfullscreen', frame)

    def test_each_video_has_a_direct_youtube_fallback(self):
        for video_id in EXPECTED:
            self.assertIn(f'https://www.youtube.com/watch?v={video_id}', self.page.links)

    def test_collection_navigation_matches_headings(self):
        for anchor in ('2026-varsity-highlights', 'elite-11', '2026-game-highlights',
                       '2025-freshman-highlights', 'pop-warner-archive', '4-vert-archive'):
            self.assertIn(f'#{anchor}', self.page.links)
            self.assertIn(f'id="{anchor}"', self.html)

    def test_homepage_leads_with_hudl_film_and_links_to_profile_separately(self):
        home = (Path(self.temp.name) / 'index.html').read_text()
        hero = home.split('<section class="hero">', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="https://www.hudl.com/video/3/16427381/6b1f875aa7147e076a9b756e"', hero)
        self.assertIn('<span class="clock">Hudl · 7:12</span>', hero)
        season = home.split('id="film">', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="https://www.hudl.com/profile/16427381"', season)
        self.assertIn('May require sign-in', season)

    def test_homepage_keeps_condensed_youtube_reel_and_runtime(self):
        home = (Path(self.temp.name) / 'index.html').read_text()
        self.assertIn('href="https://youtu.be/0H-bRKCNFqk"', home)
        self.assertIn('<b>Varsity highlights</b><span class="time">1:50</span>', home)
        self.assertIn('Condensed edition · 1:50', self.html)

    def test_camp_reel_links_and_drills(self):
        for page in ('index.html', 'recruiting/index.html'):
            html = (Path(self.temp.name) / page).read_text()
            self.assertIn('href="/film/#elite-11"', html)
            self.assertIn('data-video-id="YNFlk-Kuc30"', html)
            self.assertNotIn('<iframe', html)
        self.assertIn('elite-11-throw', (Path(self.temp.name) / 'index.html').read_text())
        for offset in (42, 90, 135, 159):
            self.assertIn(f'https://www.youtube.com/watch?v=YNFlk-Kuc30&t={offset}s',
                          self.page.links)
        self.assertIn('#088', self.html)
        self.assertIn('Film by SkillShow', self.html)

    def test_varsity_reels_lead_and_hudl_games_are_public_links(self):
        self.assertEqual([frame['src'].split('/')[-1] for frame in self.page.frames[:3]],
                         ['0H-bRKCNFqk', 'b8tn8E9kWqo', 'dawnHi-30D4'])
        prefix = 'https://www.hudl.com/video/3/16427381/'
        reels = {url for url in self.page.links if url.startswith(prefix)}
        self.assertIn(prefix + '6b1f875aa7147e076a9b756e', reels)
        self.assertEqual(len(reels), 11)
        self.assertIn('https://www.hudl.com/profile/16427381', self.page.links)
        self.assertNotIn('app.hudl.com', self.html)
        for opponent in ('El Toro', 'Dana Hills', 'El Modena', 'Charter Oak',
                         'Redlands East Valley', 'Aliso Niguel', 'Newport Harbor',
                         'Trabuco Hills', 'Foothill', 'Brea Olinda'):
            self.assertIn(opponent, self.html)

    def test_private_portal_is_an_external_link_only(self):
        self.assertIn('https://jayden-hansen-reports.danehans.workers.dev/login', self.page.links)
        self.assertNotIn('CONFIDENTIAL_TESORO_REPORT', self.html)
        self.assertNotIn('AUTH_PASSWORD_SHA256', self.html)
