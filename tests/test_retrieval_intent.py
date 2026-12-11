import unittest
from prepmate.chat_engine import requested_category, requested_level, unsupported_explicit_topics

class RetrievalIntentTests(unittest.TestCase):
    def test_sql_topic(self):
        self.assertEqual(requested_category("Suggest beginner resources for SQL"), "SQL")
    def test_python_topic(self):
        self.assertEqual(requested_category("Suggest intermediate Python resources"), "Python")
    def test_unsupported_topic_is_detected_without_a_hardcoded_category(self):
        class Retriever:
            resources = [
                {"category": "Python", "skills": ["Python", "programming"]},
                {"category": "SQL", "skills": ["SQL", "databases"]},
            ]
        self.assertEqual(
            unsupported_explicit_topics("Suggest resources for quantum computing", Retriever()),
            ["quantum computing"]
        )

    def test_unknown_topic_is_detected_alongside_a_supported_topic(self):
        class Retriever:
            resources = [
                {"category": "Python", "skills": ["Python", "programming"]},
                {"category": "SQL", "skills": ["SQL", "databases"]},
            ]
        self.assertEqual(
            unsupported_explicit_topics("Suggest resources for Python and cybersecurity", Retriever()),
            ["cybersecurity"]
        )

    def test_non_resource_information_question_is_not_intercepted(self):
        class Retriever:
            resources = [{"category": "Python", "skills": ["Python"]}]
        self.assertEqual(
            unsupported_explicit_topics("What do you think about blockchain?", Retriever()),
            []
        )

        class Retriever:
            resources = [
                {"category": "Python", "skills": ["Python", "programming"]},
                {"category": "SQL", "skills": ["SQL", "databases"]},
            ]
        self.assertEqual(
            unsupported_explicit_topics("Suggest beginner resources for Python", Retriever()),
            []
        )
    def test_general_advanced_has_no_topic_filter(self):
        self.assertIsNone(requested_category("Suggest advanced resources for my preparation"))
    def test_difficulty_detection(self):
        self.assertEqual(requested_level("Suggest advanced resources"), "Advanced")

if __name__ == "__main__":
    unittest.main()
