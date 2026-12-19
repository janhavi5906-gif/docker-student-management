
import unittest
from unittest.mock import patch

from app import create_app


class FakeCursor:
    def __init__(self):
        self.results = []
        self.result = None

    def execute(self, query, params=None):
        if "SELECT * FROM students ORDER BY" in query:
            self.results = [
                {
                    "id": 1,
                    "name": "Rahul Sharma",
                    "email": "rahul@gmail.com",
                    "course": "Computer Science",
                    "age": 21
                }
            ]

        elif "COUNT(*)" in query:
            self.result = {"total": 1}

        elif "COUNT(DISTINCT course)" in query:
            self.result = {"total_courses": 1}

        elif "AVG(age)" in query:
            self.result = {"average_age": 21}

        elif "SELECT * FROM students WHERE" in query:
            self.result = {
                "id": 1,
                "name": "Rahul Sharma",
                "email": "rahul@gmail.com",
                "course": "Computer Science",
                "age": 21
            }

    def fetchall(self):
        return self.results

    def fetchone(self):
        return self.result

    def close(self):
        pass


class FakeConnection:
    def cursor(self, dictionary=False):
        return FakeCursor()

    def commit(self):
        pass

    def close(self):
        pass


class StudentManagementTest(unittest.TestCase):

    def setUp(self):
        with patch("app.initialize_database"):
            self.app = create_app()

        self.client = self.app.test_client()

    @patch("app.routes.get_db_connection", return_value=FakeConnection())
    def test_home_page(self, mock_db):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_add_student_page(self):
        response = self.client.get("/add")
        self.assertEqual(response.status_code, 200)

    @patch("app.routes.get_db_connection", return_value=FakeConnection())
    def test_edit_student_page(self, mock_db):
        response = self.client.get("/edit/1")
        self.assertEqual(response.status_code, 200)

    @patch("app.routes.get_db_connection", return_value=FakeConnection())
    def test_delete_student(self, mock_db):
        response = self.client.post("/delete/1")
        self.assertEqual(response.status_code, 302)

    @patch("app.routes.get_db_connection", return_value=FakeConnection())
    def test_add_student(self, mock_db):
        response = self.client.post(
            "/add",
            data={
                "name": "Rahul Sharma",
                "email": "rahul@gmail.com",
                "course": "Computer Science",
                "age": "21"
            }
        )
        self.assertEqual(response.status_code, 302)


if __name__ == "__main__":
    unittest.main()
