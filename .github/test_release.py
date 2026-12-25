import unittest

from select_release import select_release


def release(tag):
    return dict(tag_name=tag, draft=False, prerelease="-" in tag, assets=[
        {"name": "Koushi-linux-x64" + suffix}
        for suffix in ("-pacman.tar.gz", ".PKGBUILD", ".PKGBUILD.sha256")
    ])


class ReleaseTests(unittest.TestCase):
    def test_highest_eligible_version(self):
        releases = [
            release("v0.43.0-beta.10"), release("v0.43.0-beta.9"),
            release("v0.42.6"), release("v0.44.0-alpha.1"),
            dict(release("v0.44.0"), draft=True),
            dict(release("v0.44.1"), prerelease=True),
        ]
        self.assertEqual(select_release(releases, "0.42.5"), "v0.43.0-beta.10")
        releases.append(release("v0.43.0"))
        self.assertEqual(select_release(releases, "0.43.0-beta.10"), "v0.43.0")

    def test_missing_assets_and_no_rollback(self):
        beta = release("v0.43.0-beta.3")
        beta["assets"].pop()
        releases = [beta, release("v0.42.5")]
        self.assertEqual(select_release(releases, "0.42.4"), "v0.42.5")
        self.assertIsNone(select_release(releases, "0.43.0-beta.2"))
        self.assertIsNone(select_release([release("v0.43.0-beta.3")], "0.43.0"))
