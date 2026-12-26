import unittest

from dependencies import migrate


class DependencyTests(unittest.TestCase):
    def test_runtime_dependency(self):
        for deps in ("'dbus'", "'dbus' 'gcc-libs'", "'dbus' libgcc",
                     "'dbus'\n  \"gcc-libs\" 'libgcc'"):
            with self.subTest(deps=deps):
                recipe = f"depends=({deps})\noptdepends=('foo: example')\n"
                expected = "depends=('dbus' 'libgcc')\noptdepends=('foo: example')\n"
                self.assertEqual(migrate(recipe), expected)
                self.assertEqual(migrate(expected), expected)

    def test_preserve_existing_version_constraints(self):
        recipe = "depends=('gcc-libs>=12' 'libgcc>=15' 'glibc>=2.38')"
        self.assertEqual(migrate(recipe), "depends=('libgcc>=15' 'glibc>=2.38')")

    def test_unknown_format_fails_closed(self):
        with self.assertRaises(ValueError):
            migrate("depends=\"$packages\"\n")
