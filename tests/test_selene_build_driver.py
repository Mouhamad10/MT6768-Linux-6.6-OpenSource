import pathlib
import unittest


SCRIPT = (pathlib.Path(__file__).parents[1] / "scripts/build_selene_6.6.sh").read_text()


class SeleneBuildDriverTests(unittest.TestCase):
    def test_uses_all_pinned_selene_fragments(self):
        for fragment in (
            "gki_defconfig",
            "mgk_64_k66_defconfig",
            "mt6768_overlay.config",
            "vendor/xiaomi.config",
            "vendor/selene.config",
        ):
            self.assertIn(fragment, SCRIPT)

    def test_does_not_package_sign_or_flash(self):
        for forbidden in ("mkbootimg", "avbtool", "fastboot", "heimdall"):
            self.assertNotIn(forbidden, SCRIPT)

    def test_builds_both_platform_and_selene_dtbs(self):
        self.assertIn("mediatek/mt6768.dtb mediatek/selene.dtb", SCRIPT)


if __name__ == "__main__":
    unittest.main()
