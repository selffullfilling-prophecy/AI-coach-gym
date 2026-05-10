from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import app.exercises.push_up.exercise_registry as exercise_registry


class ExerciseRegistryTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = exercise_registry.DB_PATH
        self.original_initialized = exercise_registry._exercise_db_initialized
        self.temp_dir = TemporaryDirectory(ignore_cleanup_errors=True)
        exercise_registry.DB_PATH = Path(self.temp_dir.name) / "app.db"
        exercise_registry._exercise_db_initialized = False

    def tearDown(self):
        exercise_registry.DB_PATH = self.original_db_path
        exercise_registry._exercise_db_initialized = self.original_initialized
        self.temp_dir.cleanup()

    def test_init_exercise_db_runs_schema_setup_once(self):
        calls = []

        with patch.object(
            exercise_registry,
            "_create_exercise_schema",
            side_effect=lambda: calls.append("called"),
        ):
            exercise_registry.init_exercise_db()
            exercise_registry.init_exercise_db()

        self.assertEqual(calls, ["called"])

    def test_list_exercises_does_not_mask_empty_database_with_default(self):
        exercise_registry.init_exercise_db()
        with exercise_registry._connect() as conn:
            conn.execute("DELETE FROM exercises")
            conn.commit()

        self.assertEqual(exercise_registry.list_exercises(), [])


if __name__ == "__main__":
    unittest.main()
