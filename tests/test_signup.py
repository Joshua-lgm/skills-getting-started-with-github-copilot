import unittest
from copy import deepcopy

from fastapi.testclient import TestClient

from src.app import activities, app


class SignupTests(unittest.TestCase):
    def setUp(self):
        self.original_activities = deepcopy(activities)
        self.client = TestClient(app)

    def tearDown(self):
        activities.clear()
        activities.update(self.original_activities)
        self.client.close()

    def test_duplicate_signup_is_rejected(self):
        url = "/activities/Chess%20Club/signup"
        params = {"email": "new-student@example.com"}

        self.assertEqual(self.client.post(url, params=params).status_code, 200)
        response = self.client.post(url, params=params)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Student is already signed up")
        self.assertEqual(activities["Chess Club"]["participants"].count(params["email"]), 1)

    def test_same_student_can_join_another_activity(self):
        params = {"email": "new-student@example.com"}

        self.assertEqual(self.client.post("/activities/Chess%20Club/signup", params=params).status_code, 200)
        self.assertEqual(self.client.post("/activities/Science%20Club/signup", params=params).status_code, 200)

    def test_unknown_activity_is_not_found(self):
        response = self.client.post("/activities/Unknown/signup", params={"email": "new-student@example.com"})

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
