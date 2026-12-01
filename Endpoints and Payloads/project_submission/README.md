# API Development and Documentation Final Project

## Trivia App

Udacity is invested in creating bonding experiences for its employees and students. A bunch of team members got the idea to hold trivia on a regular basis and created a webpage to manage the trivia app and play the game, but their API experience is limited and still needs to be built out.

That's where you come in! Help them finish the trivia app so they can start holding trivia and seeing who's the most knowledgeable of the bunch. The application must:

1. Display questions - both all questions and by category. Questions should show the question, category and difficulty rating by default and can show/hide the answer.
2. Delete questions.
3. Add questions and require that they include question and answer text.
4. Search for questions based on a text query string.
5. Play the quiz game, randomizing either all questions or within a specific category.

Completing this trivia app will give you the ability to structure plan, implement, and test an API - skills essential for enabling your future applications to communicate with others.

## Starting and Submitting the Project

[Fork](https://help.github.com/en/articles/fork-a-repo) the project repository and [clone](https://help.github.com/en/articles/cloning-a-repository) your forked repository to your machine. Work on the project locally and make sure to push all your changes to the remote repository before submitting the link to your repository in the Classroom.

## About the Stack

We started the full stack application for you. It is designed with some key functional areas:

### Backend

The [backend](./backend/README.md) directory contains a partially completed Flask and SQLAlchemy server. You will work primarily in `__init__.py` to define your endpoints and can reference models.py for DB and SQLAlchemy setup. These are the files you'd want to edit in the backend:

1. `backend/flaskr/__init__.py`
2. `backend/test_flaskr.py`

> View the [Backend README](./backend/README.md) for more details.

### Frontend

The [frontend](./frontend/README.md) directory contains a complete React frontend to consume the data from the Flask server. If you have prior experience building a frontend application, you should feel free to edit the endpoints as you see fit for the backend you design. If you do not have prior experience building a frontend application, you should read through the frontend code before starting and make notes regarding:

1. What are the end points and HTTP methods the frontend is expecting to consume?
2. How are the requests from the frontend formatted? Are they expecting certain parameters or payloads?

Pay special attention to what data the frontend is expecting from each API response to help guide how you format your API. The places where you may change the frontend behavior, and where you should be looking for the above information, are marked with `TODO`. These are the files you'd want to edit in the frontend:

1. `frontend/src/components/QuestionView.js`
2. `frontend/src/components/FormView.js`
3. `frontend/src/components/QuizView.js`

By making notes ahead of time, you will practice the core skill of being able to read and understand code and will have a simple plan to follow to build out the endpoints of your backend API.

> View the [Frontend README](./frontend/README.md) for more details.

## API Endpoint Documentation

### GET '/categories'

- Fetches all available categories.
- Request Arguments: None.
- Returns: A `categories` object mapping category IDs to category names.

```json
{
  "success": true,
  "status": 200,
  "categories": {
    "1": "Science",
    "2": "Art",
    "3": "Geography",
    "4": "History",
    "5": "Entertainment",
    "6": "Sports"
  }
}
```

### GET '/questions?page=${integer}'

- Fetches a page of questions, with up to 10 questions per page.
- Request Arguments: `page` - optional page number; defaults to `1`.
- Returns: The questions for the page, the total number of questions, all categories, and the category of the last question on the page.

```json
{
  "success": true,
  "status": 200,
  "questions": [
    {
      "id": 1,
      "question": "What is the largest planet in our solar system?",
      "answer": "Jupiter",
      "difficulty": 2,
      "category": 1
    }
  ],
  "totalQuestions": 100,
  "categories": {
    "1": "Science",
    "2": "Art",
    "3": "Geography",
    "4": "History",
    "5": "Entertainment",
    "6": "Sports"
  },
  "current_category": "Science"
}
```

### GET '/categories/${category_id}/questions'

- Fetches questions belonging to the specified category.
- Request Arguments: `category_id` - category ID.
- Returns: The questions in that category, the total number of questions, and the category name.

```json
{
  "success": true,
  "status": 200,
  "questions": [
    {
      "question": "What is the largest planet in our solar system?",
      "answer": "Jupiter",
      "difficulty": 2
    }
  ],
  "totalQuestions": 10,
  "current_category": "Science"
}
```

### DELETE '/categories/${category_id}/questions/${question_id}'

- Deletes the specified question.
- Request Arguments: `category_id` - category ID; `question_id` - question ID.
- Returns: The deleted question ID, category name, and the remaining questions in that category.

```json
{
  "success": true,
  "deleted": 1,
  "category": "Science",
  "questions": [
    {
      "question": "What is the largest planet in our solar system?",
      "answer": "Jupiter",
      "difficulty": 2
    }
  ]
}
```

### POST '/add'

- Adds a question.
- Request Arguments: A JSON body with `question`, `answer`, `category` (category ID), and `difficulty`.
- Returns: The created question ID, category name, and the questions in the current page.

Example request body:

```json
{
  "question": "What is the largest planet in our solar system?",
  "answer": "Jupiter",
  "category": 1,
  "difficulty": 2
}
```

```json
{
  "success": true,
  "status": 200,
  "created": 101,
  "category": "Science",
  "questions": [
    {
      "question": "What is the largest planet in our solar system?",
      "answer": "Jupiter",
      "difficulty": 2
    }
  ]
}
```

### POST '/questions'

- Searches questions whose question text contains the search term.
- Request Arguments: A JSON body with `searchTerm`.
- Returns: Matching questions, their total count, and the category of the last question in the returned page. The category is an empty string when there are no matches.

Example request body:

```json
{
  "searchTerm": "largest planet"
}
```

```json
{
  "success": true,
  "status": 200,
  "current_category": "Science",
  "questions": [
    {
      "id": 1,
      "question": "What is the largest planet in our solar system?",
      "answer": "Jupiter",
      "difficulty": 2,
      "category": 1
    }
  ],
  "totalQuestions": 1
}
```

### POST '/quizzes'

- Fetches a random question that has not already been asked in the selected category, or across all categories.
- Request Arguments: A JSON body with `previous_questions` (an array of question IDs) and `quiz_category` (an object containing `id` and `type`; use ID `0` for all categories).
- Returns: A question object, or `null` when no eligible questions remain.

Example request body:

```json
{
  "previous_questions": [1, 4, 20, 15],
  "quiz_category": {
    "id": 1,
    "type": "Science"
  }
}
```

```json
{
  "success": true,
  "status": 200,
  "question": {
    "id": 1,
    "question": "What is the largest planet in our solar system?",
    "answer": "Jupiter",
    "difficulty": 2,
    "category_id": 1
  }
}
```

When no eligible questions remain, `question` is `null`. For an all-category request, the current backend returns `category_id` as `null`; for a specific category, it returns that category's ID.

__AI Disclosure__

AI was not used to write code, but was used as an aid to write documentation.