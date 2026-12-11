import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepmate import database

class DatabaseTests(unittest.TestCase):
    def test_memory_upsert_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.sqlite3"
            with patch.object(database, "DB_DIR", Path(tmp)), patch.object(database, "DB_PATH", db):
                database.initialize_database()
                database.upsert_memory("test-user", "target_role", "Data Scientist")
                database.upsert_memory("test-user", "target_role", "ML Engineer")
                self.assertEqual(database.get_memories("test-user")["target_role"], "ML Engineer")
                database.save_turn("test-user", "Suggest Python resources", "Here are resources", ["R001", "R002"])
                turns = database.get_recent_turns("test-user")
                self.assertEqual(turns[-1]["resource_ids"], ["R001", "R002"])

if __name__ == "__main__":
    unittest.main()
