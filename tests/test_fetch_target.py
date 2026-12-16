import unittest

from tools.fetch_target import platform_index, resolve_component, resolve_target, validate_all


SOURCES = platform_index(
    {
        "schema": 1,
        "sources": [
            {
                "name": "kernel-6.6",
                "url": "https://gitlab.com/mt6768-dev/kernel-6.6.git",
                "revision": "6b8fa3c7e38bbd7e08a5b8cfa49879c34f10b4b2",
            }
        ],
    }
)


class TargetConfigurationTests(unittest.TestCase):
    def test_resolves_locked_component(self):
        resolved = resolve_component("kernel", {"enabled": True, "source_lock": "kernel-6.6"}, SOURCES)
        self.assertEqual(resolved["revision"], SOURCES["kernel-6.6"]["revision"])

    def test_disabled_component_allows_blank_placeholder(self):
        self.assertIsNone(resolve_component("board_source", {"enabled": False, "url": "", "revision": ""}, SOURCES))

    def test_disabled_target_cannot_be_fetched(self):
        config = {"schema": 1, "targets": {"a41": {"enabled": False, "components": {}}}}
        with self.assertRaisesRegex(ValueError, "is disabled"):
            resolve_target(config, "a41", SOURCES)

    def test_allows_valid_disabled_future_targets(self):
        config = {
            "schema": 1,
            "targets": {
                "a32": {
                    "enabled": False,
                    "components": {"board_source": {"enabled": False, "url": "", "revision": ""}},
                }
            },
        }
        validate_all(config, SOURCES)


if __name__ == "__main__":
    unittest.main()
