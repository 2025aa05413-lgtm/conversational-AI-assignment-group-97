import unittest
from prepmate.memory import extract_profile_facts

class MemoryExtractionTests(unittest.TestCase):
    def test_extracts_explicit_profile(self):
        facts = extract_profile_facts(
            "I'm targeting a Data Scientist position. My preferred skills are Python, SQL and Machine Learning. I have 3 months to prepare. My experience level is intermediate."
        )
        self.assertEqual(facts["target_role"], "Data Scientist")
        self.assertEqual(facts["timeline"], "3 months")
        self.assertEqual(facts["experience_level"], "Intermediate")
        self.assertIn("Python", facts["preferred_skills"])
        self.assertIn("SQL", facts["preferred_skills"])

    def test_resource_difficulty_does_not_overwrite_experience(self):
        facts = extract_profile_facts("Can you suggest advanced resources for my preparation?")
        self.assertNotIn("experience_level", facts)

    def test_explicit_level_update_is_captured(self):
        facts = extract_profile_facts("My experience level is advanced.")
        self.assertEqual(facts["experience_level"], "Advanced")

    def test_no_unprompted_skill_capture(self):
        facts = extract_profile_facts("I need resources about Python and SQL.")
        self.assertNotIn("preferred_skills", facts)

    def test_placement_resource_request_does_not_set_target_role(self):
        from prepmate.memory import extract_profile_facts
        facts = extract_profile_facts("Suggest aptitude resources for placements.")
        self.assertNotIn("target_role", facts)

    def test_project_request_captures_explicit_data_scientist_role(self):
        from prepmate.memory import extract_profile_facts
        facts = extract_profile_facts("Suggest practical projects for a Data Scientist role.")
        self.assertEqual(facts.get("target_role"), "Data Scientist")

    def test_ml_engineer_role_is_captured(self):
        from prepmate.memory import extract_profile_facts
        facts = extract_profile_facts("I'm preparing for an ML Engineer role.")
        self.assertEqual(facts.get("target_role"), "ML Engineer")


    def test_legacy_invalid_role_is_removed_from_saved_profile(self):
        from prepmate.database import upsert_memory, get_memories
        from prepmate.memory import update_memory_from_message
        profile_id = "legacy-invalid-role-test"
        upsert_memory(profile_id, "target_role", "Placements")
        memories = update_memory_from_message(profile_id, "Suggest aptitude resources for placements.")
        self.assertNotIn("target_role", memories)

    def test_valid_saved_role_is_preserved(self):
        from prepmate.database import upsert_memory, get_memories
        from prepmate.memory import update_memory_from_message
        profile_id = "valid-role-preservation-test"
        upsert_memory(profile_id, "target_role", "Data Scientist")
        memories = update_memory_from_message(profile_id, "Suggest aptitude resources for placements.")
        self.assertEqual(memories.get("target_role"), "Data Scientist")

if __name__ == "__main__":
    unittest.main()
