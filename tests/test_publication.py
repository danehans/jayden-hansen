import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_content import ROOT, UNSAFE, errors, read_markdown
from check_site import check


class PublicationChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "site/content", self.root / "site/content")
        shutil.copy2(ROOT / "site/hugo.toml", self.root / "site/hugo.toml")
        self.page = self.root / "site/content/recruiting/index.md"

    def tearDown(self):
        self.temp.cleanup()

    def edit(self, old, new):
        self.page.write_text(self.page.read_text().replace(old, new))

    def test_launch_content_passes(self):
        self.assertEqual(errors(self.root), [])

    def test_unapproved_publication_fails(self):
        self.edit("approved = true", "approved = false")
        self.assertTrue(any("approved=true" in e for e in errors(self.root)))

    def test_private_draft_fails(self):
        self.edit("[params]", "draft = true\n[params]")
        self.edit("audience = 'public'", "audience = 'internal'")
        self.assertTrue(any("EVEN FOR DRAFTS" in e for e in errors(self.root)))

    def test_private_marker_fails(self):
        self.page.write_text(self.page.read_text() + "\nCONFIDENTIAL_TESORO_REPORT\n")
        self.assertTrue(any("private marker" in e for e in errors(self.root)))

    def test_authenticated_film_url_fails(self):
        self.page.write_text(self.page.read_text() + "\nhttps://app.hudl.com/watch/team/1\n")
        self.assertTrue(errors(self.root))

    def test_signed_in_recruiting_url_fails(self):
        self.page.write_text(self.page.read_text() + "\nhttps://recruit-match.ncsasports.org/clientrms/athlete_profiles/example\n")
        self.assertTrue(errors(self.root))

    def test_only_confirmed_ncsa_profile_url_is_allowed(self):
        url = 'https://recruit-match.ncsasports.org/clientrms/athlete_profiles/16160133'
        for ending in ('', '\n', "'", '"', ')', '<'):
            self.assertIsNone(UNSAFE.search(url + ending))
        for ending in ('0', '/edit', '?token=example', '#account'):
            self.assertIsNotNone(UNSAFE.search(url + ending))
        self.assertIsNotNone(UNSAFE.search(url.replace('16160133', '16160134')))

    def test_symlink_fails(self):
        (self.root / "site/content/leak.md").symlink_to(self.page)
        self.assertTrue(any("symlink" in e for e in errors(self.root)))

    def test_video_file_fails(self):
        (self.root / "site/content/reel.mp4").write_bytes(b"video")
        self.assertTrue(any("host video externally" in e for e in errors(self.root)))

    def test_private_directory_fails(self):
        (self.root / "reports").mkdir()
        self.assertTrue(any("PRIVATE reports" in e for e in errors(self.root)))

    def test_public_draft_allowed_without_approval(self):
        self.edit("[params]", "draft = true\n[params]")
        self.edit("approved = true", "approved = false")
        self.assertEqual(errors(self.root), [])

    def test_build_drafts_config_rejected(self):
        config = self.root / "site/hugo.toml"
        config.write_text("buildDrafts = true\n" + config.read_text())
        self.assertTrue(any("drafts/future" in e for e in errors(self.root)))

    def test_broken_generated_link_fails(self):
        dest = self.root / "output"
        dest.mkdir()
        (dest / "index.html").write_text('<title>Test</title><main><h1>Test</h1><a href="/missing/">Missing</a></main>')
        self.assertTrue(any("broken local link" in e for e in check(dest.resolve(), "https://www.jayden-hansen.com/")))


if __name__ == "__main__":
    unittest.main()
