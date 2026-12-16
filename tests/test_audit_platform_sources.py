import unittest

from tools.audit_platform_sources import kernel_version, validate_source


class SourceValidationTests(unittest.TestCase):
    def test_versioned_source_name_is_valid(self):
        source = {
            "name": "mt6768-connectivity-6.6",
            "url": "https://gitlab.com/mt6768-dev/mt6768-connectivity-6.6.git",
            "revision": "f3da62423e7995232d9b07e22f3827829ee94615",
        }
        self.assertEqual(validate_source(source), tuple(source.values()))

    def test_rejects_path_traversal_name(self):
        source = {
            "name": "../kernel",
            "url": "https://gitlab.com/mt6768-dev/kernel-6.6.git",
            "revision": "6b8fa3c7e38bbd7e08a5b8cfa49879c34f10b4b2",
        }
        with self.assertRaisesRegex(ValueError, "invalid source name"):
            validate_source(source)

    def test_reads_kernel_version(self):
        self.assertEqual(
            kernel_version("VERSION = 6\nPATCHLEVEL = 6\nSUBLEVEL = 144\n"),
            "6.6.144",
        )


if __name__ == "__main__":
    unittest.main()
