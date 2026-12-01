import os
import unittest
import json
from flaskr import create_app
from models import db, Question, Category


class TriviaTestCase(unittest.TestCase):
    """This class represents the trivia test case"""

    def setUp(self):
        """Define test variables and initialize app."""
        self.database_name = "trivia_test"
        self.database_user = "postgres"
        self.database_password = "password"
        self.database_host = "localhost:5432"
        self.database_path = f"postgresql://{self.database_user}:{self.database_password}@{self.database_host}/{self.database_name}"

        self.question_to_create = {'question': 'test', 'answer': 'test', 'category': 1, 'difficulty': 1,}
        self.quiz_to_create = {'previous_questions': [16], 'quiz_category': 'Art'}

        # Create app with the test configuration
        self.app = create_app({
            "SQLALCHEMY_DATABASE_URI": self.database_path,
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "TESTING": True
        })
        self.client = self.app.test_client()

        # Bind the app to the current context and create all tables
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        """Executed after each test"""
        with self.app.app_context():
            db.session.remove()
            # db.drop_all()

    """
    TODO
    Write at least one test for each test for successful operation and for expected errors.
    """
    def test_get_categories(self):
        res = self.client.get('/categories')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["success"], True)
        self.assertTrue(len(data['categories']))

    def test_get_questions(self):
        res = self.client.get('/questions')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["success"], True)
        self.assertTrue(len(data['categories']))
        self.assertTrue(len(data['questions']))

    def test_create_question(self):
            res = self.client.post('/add', json=self.question_to_create)
            data = json.loads(res.data)
    
            self.assertEqual(res.status_code, 200)
            self.assertEqual(data["success"], True)
            self.assertTrue(data['created'])
            self.assertTrue(data['category'])
            self.assertTrue(data['questions'])

    def test_delete_question(self):
        res = self.client.delete('/categories/5/questions/4')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["success"], True)
        self.assertEqual(data['deleted'], 4)

    def test_get_category_questions(self):
        res = self.client.get('/categories/1/questions')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["success"], True)
        self.assertTrue(len(data['current_category']))
        self.assertTrue(len(data['questions']))
        self.assertTrue(data['totalQuestions'] > 0)

    def test_create_quiz(self):
        res = self.client.post('/quizzes', json=self.quiz_to_create)
        data = json.loads(res.data)
        question = data['question']

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data['success'], True)
        self.assertTrue(len(question))

# Make the tests conveniently executable
if __name__ == "__main__":
    unittest.main()
