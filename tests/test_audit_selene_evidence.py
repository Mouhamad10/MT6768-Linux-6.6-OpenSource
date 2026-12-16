import copy
import json
import pathlib
import unittest

from tools.audit_selene_evidence import validate


ROOT = pathlib.Path(__file__).parents[1]
EVIDENCE = json.loads((ROOT / "sources/selene-prebuilt-evidence.json").read_text())
LOCK = json.loads((ROOT / "sources/platform.lock.json").read_text())


class SeleneEvidenceTests(unittest.TestCase):
    def test_repository_contract_matches_supplied_evidence(self):
        result = validate(EVIDENCE, LOCK)
        self.assertEqual(result["verified_module_samples"], 4)

    def test_rejects_release_revision_mismatch(self):
        data = copy.deepcopy(EVIDENCE)
        data["kernel"]["revision"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "release and pinned revision disagree"):
            validate(data, LOCK)

    def test_rejects_binary_publication_claim(self):
        data = copy.deepcopy(EVIDENCE)
        data["archive"]["published_in_repository"] = True
        with self.assertRaisesRegex(ValueError, "must not be published"):
            validate(data, LOCK)


if __name__ == "__main__":
    unittest.main()
