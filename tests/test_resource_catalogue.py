import json
import unittest
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "resources.json"

class ResourceCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resources = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    def test_resource_ids_are_unique(self):
        ids = [item["id"] for item in self.resources]
        self.assertEqual(len(ids), len(set(ids)))

    def test_required_fields_exist(self):
        required = {"id", "title", "category", "level", "skills", "description", "url"}
        for item in self.resources:
            self.assertTrue(required.issubset(item.keys()), item.get("id"))

    def test_levels_are_valid(self):
        allowed = {"Beginner", "Intermediate", "Advanced"}
        self.assertTrue(all(item["level"] in allowed for item in self.resources))

    def test_urls_use_http_or_https(self):
        self.assertTrue(all(item["url"].startswith(("https://", "http://")) for item in self.resources))

    def test_catalogue_contains_at_least_sixty_resources(self):
        self.assertGreaterEqual(len(self.resources), 70)

    def test_placement_domains_are_covered(self):
        categories = {item["category"] for item in self.resources}
        for expected in ["Aptitude", "Logical Reasoning", "Verbal Ability", "SQL", "Python",
                         "Machine Learning", "Statistics", "Interview Preparation",
                         "Data Analyst", "ML Engineering", "Projects"]:
            self.assertIn(expected, categories)

    def test_new_resources_have_role_and_type_metadata(self):
        added = [item for item in self.resources if int(item["id"][1:]) >= 31]
        self.assertTrue(all(item.get("target_roles") for item in added))
        self.assertTrue(all(item.get("resource_type") for item in added))

if __name__ == "__main__":
    unittest.main()
