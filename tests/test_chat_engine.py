import unittest
import uuid
from prepmate.chat_engine import PrepMateEngine
from prepmate.database import get_memories

class FakeRetriever:
    def search(self, query, top_k=5, level=None, category=None):
        items = [
            {"title": "Advanced SQL Interview Patterns", "category": "SQL", "level": "Advanced", "skills": ["SQL"], "description": "Window functions and complex joins", "similarity": 0.72},
            {"title": "Python Fundamentals", "category": "Python", "level": "Beginner", "skills": ["Python"], "description": "Python basics", "similarity": 0.74},
            {"title": "Advanced Python Practice", "category": "Python", "level": "Advanced", "skills": ["Python"], "description": "Advanced Python patterns", "similarity": 0.69},
            {"title": "SQL for Data Analysis", "category": "SQL", "level": "Beginner", "skills": ["SQL"], "description": "SQL basics", "similarity": 0.73},
            {"title": "Statistics for Data Science", "category": "Statistics", "level": "Beginner", "skills": ["Statistics"], "description": "Statistics basics", "similarity": 0.71},
            {"title": "Intermediate Python Practice", "category": "Python", "level": "Intermediate", "skills": ["Python"], "description": "Python practice", "similarity": 0.70}
        ]
        if level:
            items = [item for item in items if item["level"].lower() == level.lower()]
        if category:
            items = [item for item in items if item["category"].lower() == category.lower()]
        return items[:top_k]

class ChatEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = PrepMateEngine(FakeRetriever())
        self.profile_id = "unit-test-chat-engine-" + uuid.uuid4().hex

    def test_advanced_request_does_not_change_saved_level(self):
        self.engine.respond(self.profile_id, "My experience level is intermediate. I prefer Python and SQL.")
        self.engine.respond(self.profile_id, "Can you suggest advanced resources?")
        memories = get_memories(self.profile_id)
        self.assertEqual(memories["experience_level"], "Intermediate")

    def test_preparation_preferences_is_memory_intent(self):
        self.engine.respond(self.profile_id, "My target role is Data Scientist.")
        result = self.engine.respond(self.profile_id, "What are my preparation preferences?")
        self.assertIn("Here is the preparation profile", result["text"])
        self.assertEqual(result["resources"], [])
        self.assertEqual(result["text"].count("Your saved profile"), 0)

    def test_advanced_resources_are_filtered_to_advanced_level(self):
        result = self.engine.respond(self.profile_id, "Suggest advanced resources")
        self.assertTrue(result["resources"])
        self.assertTrue(all(item["level"] == "Advanced" for item in result["resources"]))

    def test_advanced_query_does_not_change_memory_and_excludes_beginner(self):
        self.engine.respond(self.profile_id, "My experience level is intermediate.")
        result = self.engine.respond(self.profile_id, "Can you suggest advanced resources for my preparation?")
        self.assertTrue(all(item["level"] == "Advanced" for item in result["resources"]))
        self.assertEqual(result["memories"]["experience_level"], "Intermediate")


    def test_beginner_sql_request_returns_only_sql_category(self):
        result = self.engine.respond(self.profile_id, "Suggest beginner resources for SQL.")
        self.assertTrue(result["resources"])
        self.assertTrue(all(item["category"] == "SQL" for item in result["resources"]))
        self.assertTrue(all(item["level"] == "Beginner" for item in result["resources"]))

    def test_intermediate_python_request_returns_only_python_category(self):
        result = self.engine.respond(self.profile_id, "Suggest intermediate Python resources.")
        self.assertTrue(result["resources"])
        self.assertTrue(all(item["category"] == "Python" for item in result["resources"]))
        self.assertTrue(all(item["level"] == "Intermediate" for item in result["resources"]))


    def test_target_role_question_returns_saved_role_without_resources(self):
        from prepmate.database import upsert_memory
        upsert_memory(self.profile_id, "target_role", "Data Scientist")
        result = self.engine.respond(self.profile_id, "What is my target role?")
        self.assertIn("Your saved target role is **Data Scientist**.", result["text"])
        self.assertEqual(result["resources"], [])

    def test_target_role_question_handles_missing_role_without_resource_search(self):
        from prepmate.database import delete_memory
        delete_memory(self.profile_id, "target_role")
        result = self.engine.respond(self.profile_id, "What is my target role?")
        self.assertIn("don't currently have a target role saved", result["text"])
        self.assertEqual(result["resources"], [])


    def test_follow_up_advanced_ones_inherits_previous_python_category(self):
        profile = "context-python-advanced-test"
        first = self.engine.respond(profile, "Suggest Python resources.")
        self.assertTrue(first["resources"])
        follow_up = self.engine.respond(profile, "Can you suggest some advanced ones?")
        self.assertEqual(follow_up["context"]["categories"], ["Python"])
        self.assertEqual(follow_up["context"]["level"], "Advanced")
        self.assertTrue(follow_up["resources"])
        self.assertTrue(all(item["category"] == "Python" for item in follow_up["resources"]))
        self.assertTrue(all(item["level"] == "Advanced" for item in follow_up["resources"]))

    def test_what_about_sql_inherits_previous_difficulty(self):
        profile = "context-topic-switch-test"
        self.engine.respond(profile, "Suggest advanced Python resources.")
        follow_up = self.engine.respond(profile, "What about SQL?")
        self.assertEqual(follow_up["context"]["categories"], ["SQL"])
        self.assertEqual(follow_up["context"]["level"], "Advanced")
        self.assertTrue(follow_up["resources"])
        self.assertTrue(all(item["category"] == "SQL" for item in follow_up["resources"]))
        self.assertTrue(all(item["level"] == "Advanced" for item in follow_up["resources"]))

    def test_more_resources_inherits_latest_category_and_level(self):
        profile = "context-more-resources-test"
        self.engine.respond(profile, "Suggest beginner Python resources.")
        follow_up = self.engine.respond(profile, "Give me more resources.")
        self.assertEqual(follow_up["context"]["categories"], ["Python"])
        self.assertEqual(follow_up["context"]["level"], "Beginner")
        self.assertTrue(all(item["category"] == "Python" for item in follow_up["resources"]))
        self.assertTrue(all(item["level"] == "Beginner" for item in follow_up["resources"]))

    def test_standalone_new_category_does_not_inherit_old_difficulty(self):
        profile = "context-independent-query-test"
        self.engine.respond(profile, "Suggest advanced Python resources.")
        result = self.engine.respond(profile, "Suggest SQL resources.")
        self.assertEqual(result["context"]["categories"], ["SQL"])
        self.assertIsNone(result["context"]["level"])
        self.assertTrue(all(item["category"] == "SQL" for item in result["resources"]))


    def test_explicit_follow_up_difficulty_overrides_previous_difficulty(self):
        profile = "context-explicit-override-test-" + uuid.uuid4().hex
        self.engine.respond(profile, "Suggest advanced Python resources.")
        follow_up = self.engine.respond(profile, "What about SQL at beginner level?")
        self.assertEqual(follow_up["context"]["categories"], ["SQL"])
        self.assertEqual(follow_up["context"]["level"], "Beginner")
        self.assertTrue(follow_up["resources"])
        self.assertTrue(all(item["category"] == "SQL" for item in follow_up["resources"]))
        self.assertTrue(all(item["level"] == "Beginner" for item in follow_up["resources"]))

    def test_context_survives_multiple_follow_up_turns(self):
        profile = "context-multi-step-test-" + uuid.uuid4().hex
        self.engine.respond(profile, "Suggest advanced Python resources.")
        second = self.engine.respond(profile, "Give me more resources.")
        self.assertEqual(second["context"]["categories"], ["Python"])
        self.assertEqual(second["context"]["level"], "Advanced")
        third = self.engine.respond(profile, "What about SQL?")
        self.assertEqual(third["context"]["categories"], ["SQL"])
        self.assertEqual(third["context"]["level"], "Advanced")
        self.assertTrue(all(item["category"] == "SQL" for item in third["resources"]))
        self.assertTrue(all(item["level"] == "Advanced" for item in third["resources"]))


    def test_more_request_excludes_previously_shown_resources_and_returns_new_ones(self):
        class ManyPythonRetriever:
            def search(self, query, top_k=5, level=None, category=None):
                rows = [
                    {"id": f"PY{i}", "title": f"Python Resource {i}", "category": "Python",
                     "level": "Advanced", "skills": ["Python"], "description": "Advanced Python",
                     "similarity": 0.9 - i * 0.01}
                    for i in range(1, 8)
                ]
                if level:
                    rows = [r for r in rows if r["level"].lower() == level.lower()]
                if category:
                    rows = [r for r in rows if r["category"].lower() == category.lower()]
                return rows[:top_k]

        engine = PrepMateEngine(ManyPythonRetriever())
        profile = "resource-diversity-test-" + uuid.uuid4().hex
        first = engine.respond(profile, "Suggest advanced Python resources.")
        second = engine.respond(profile, "Can you suggest some more?")
        first_ids = {item["id"] for item in first["resources"]}
        second_ids = {item["id"] for item in second["resources"]}
        self.assertEqual(len(first_ids), 5)
        self.assertTrue(second_ids)
        self.assertTrue(first_ids.isdisjoint(second_ids))
        self.assertTrue(all(item["category"] == "Python" for item in second["resources"]))
        self.assertTrue(all(item["level"] == "Advanced" for item in second["resources"]))

    def test_more_request_does_not_repeat_when_catalogue_is_exhausted(self):
        from pathlib import Path
        import json
        from prepmate.config import DATA_PATH

        class RealCatalogueRetriever:
            def __init__(self):
                self.rows = json.loads(DATA_PATH.read_text(encoding="utf-8"))
            def search(self, query, top_k=5, level=None, category=None):
                rows = [dict(r, similarity=0.8) for r in self.rows]
                if level:
                    rows = [r for r in rows if r["level"].lower() == level.lower()]
                if category:
                    rows = [r for r in rows if r["category"].lower() == category.lower()]
                return rows[:top_k]

        engine = PrepMateEngine(RealCatalogueRetriever())
        profile = "resource-exhaustion-test-" + uuid.uuid4().hex
        first = engine.respond(profile, "Suggest advanced Python resources.")
        second = engine.respond(profile, "Can you suggest some more?")
        self.assertEqual({r["id"] for r in first["resources"]}, {"R039", "R063"})
        self.assertEqual(second["resources"], [])
        self.assertIn("already seen all the matching resources", second["text"])
        self.assertTrue(second["excluded_resource_ids"])

if __name__ == "__main__":
    unittest.main()
