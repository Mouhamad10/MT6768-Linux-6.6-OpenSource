import unittest

from tools.audit_device_sources import validate_device


def selene_entry():
    return {
        "codename": "selene",
        "models": ["Redmi 10 2022"],
        "source": {
            "url": "https://github.com/MiCode/Xiaomi_Kernel_OpenSource.git",
            "revision": "6a5cdd2759876185ce2381313fef9752d7cb56a4",
            "license": "GPL-2.0",
        },
        "required_paths": ["arch/arm64/configs/selene_defconfig"],
    }


class DeviceValidationTests(unittest.TestCase):
    def test_accepts_pinned_selene_source(self):
        validate_device(selene_entry())

    def test_rejects_untrusted_source(self):
        entry = selene_entry()
        entry["source"]["url"] = "https://example.invalid/kernel.git"
        with self.assertRaisesRegex(ValueError, "untrusted device source"):
            validate_device(entry)

    def test_rejects_path_traversal(self):
        entry = selene_entry()
        entry["required_paths"] = ["../secret"]
        with self.assertRaisesRegex(ValueError, "unsafe required path"):
            validate_device(entry)


if __name__ == "__main__":
    unittest.main()
