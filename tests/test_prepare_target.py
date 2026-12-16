import pathlib
import tempfile
import unittest

from tools.prepare_target import safe_relative_path


class TargetPreparationTests(unittest.TestCase):
    def test_accepts_source_path(self):
        self.assertEqual(
            safe_relative_path("arch/arm64/configs/mgk_64_k66_defconfig", "defconfig"),
            pathlib.PurePosixPath("arch/arm64/configs/mgk_64_k66_defconfig"),
        )

    def test_rejects_path_escape(self):
        with self.assertRaisesRegex(ValueError, "unsafe patch"):
            safe_relative_path("../outside.patch", "patch")


if __name__ == "__main__":
    unittest.main()
