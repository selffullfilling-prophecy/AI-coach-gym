import unittest

from fastapi.testclient import TestClient

from app.api.main import create_app


class FastApiBackendTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_root_is_not_the_frontend(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 404)

    def test_exercises_endpoint_lists_builtin_exercises(self):
        response = self.client.get("/exercises")

        self.assertEqual(response.status_code, 200)
        slugs = {item["slug"] for item in response.json()}
        self.assertTrue({"pushup", "taekwondo"}.issubset(slugs))

    def test_missing_analysis_job_returns_404(self):
        response = self.client.get("/analyses/missing-job-id")

        self.assertEqual(response.status_code, 404)

    def test_create_exercise_requires_admin_role_header(self):
        response = self.client.post(
            "/exercises",
            json={"title": "Squat", "slug": "squat", "description": ""},
        )

        self.assertEqual(response.status_code, 403)

    def test_missing_moments_job_returns_404(self):
        response = self.client.post(
            "/analyses/missing-job-id/moments",
            json={"target_pct": 5},
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
