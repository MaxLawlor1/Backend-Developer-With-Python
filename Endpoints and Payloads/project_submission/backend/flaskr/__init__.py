from flask import Flask, request, abort, jsonify
from flask_cors import CORS
from sqlalchemy.sql.expression import func
import random

from models import setup_db, Question, Category, db

QUESTIONS_PER_PAGE = 10

def paginate_questions(request, selection):
    page = request.args.get('page', 1, type=int)
    start = (page-1) * QUESTIONS_PER_PAGE
    end = start + QUESTIONS_PER_PAGE

    questions = [question.format() for question in selection]
    current_questions = questions[start:end]

    return current_questions

def create_app(test_config=None):
    # create and configure the app
    app = Flask(__name__)

    if test_config is None:
        setup_db(app)
    else:
        database_path = test_config.get('SQLALCHEMY_DATABASE_URI')
        setup_db(app, database_path=database_path)

    """
    @DONE: Set up CORS. Allow '*' for origins. Delete the sample route after completing the TODOs
    """
    CORS(app)

    with app.app_context():
        db.create_all()

    """
    @DONE: Use the after_request decorator to set Access-Control-Allow
    """
    @app.after_request
    def after_request(response):
        response.headers.add(
            "Access-Control-Allow-Headers", "Content-Type,Authorization,true"
        )
        response.headers.add(
            "Access-Control-Allow-Methods", "GET,PUT,POST,DELETE,OPTIONS"
        )
        return response

    """
    @DONE:
    Create an endpoint to handle GET requests
    for all available categories.
    """
    @app.route('/categories')
    def get_categories():
        categories = Category.query.order_by(Category.id).all()
        if len(categories) == 0:
            abort(404)
        
        return jsonify({
            'success': True,
            'status': 200,
            'categories': {
                str(category.id): category.type
            for category in categories}
        })

    """
    @DONE:
    Create an endpoint to handle GET requests for questions,
    including pagination (every 10 questions).
    This endpoint should return a list of questions,
    number of total questions, current category, categories.

    TEST: At this point, when you start the application
    you should see questions and categories generated,
    ten questions per page and pagination at the bottom of the screen for three pages.
    Clicking on the page numbers should update the questions.
    """
    @app.route('/questions')
    def get_questions():
        try:
            categories = Category.query.order_by(Category.id).all()
            if len(categories) == 0:
                abort(404)

            selection = Question.query.order_by(Question.category, Question.id).all()
            if len(selection) == 0:
                abort(404)
            current_questions = paginate_questions(request, selection)

            # Current category is the category of the last question on the page
            current_category = Category.query.filter(Category.id==current_questions[-1]['category']).one()
            # if current_category is None:
            #     abort(404)
        except:
            abort(422)

        return jsonify({
            'success': True,
            'status': 200, 
            'categories': {
                str(category.id): category.type
                for category in categories
            },
            'current_category': current_category.type,
            'questions': [{
                'id': question['id'],
                'question': question['question'],
                'answer': question['answer'],
                'difficulty': question['difficulty'],
                'category': question['category'],
            } for question in current_questions],
            'totalQuestions': len(selection),
        })

    """
    @DONE:
    Create an endpoint to DELETE question using a question ID.

    TEST: When you click the trash icon next to a question, the question will be removed.
    This removal will persist in the database and when you refresh the page.
    """
    @app.route('/categories/<int:category_id>/questions/<int:question_id>', methods=['DELETE'])
    def delete_question(category_id, question_id):
        try:
            question = Question.query.filter(Question.id==question_id).one()
            if question is None:
                abort(404)

            question.delete()

            current_category = Category.query.filter(Category.id==category_id).one()
            if current_category is None:
                abort(404)

            selection = Question.query.order_by(Question.id).filter(Question.category==category_id).all()
            if len(selection) == 0:
                abort(404)

            current_questions = paginate_questions(request, selection)


            return jsonify({
                'success': True,
                'deleted': question_id,
                'category': current_category.type,
                'questions': [{
                    'question': question['question'],
                    'answer': question['answer'],
                    'difficulty': question['difficulty']
                    } for question in current_questions]
            })

        except Exception as e:
            print(e)
            abort(422, e)

    """
    @DONE:
    Create an endpoint to POST a new question,
    which will require the question and answer text,
    category, and difficulty score.

    TEST: When you submit a question on the "Add" tab,
    the form will clear and the question will appear at the end of the last page
    of the questions list in the "List" tab.
    """
    @app.route('/add', methods=['POST'])
    def create_question():
        body = request.get_json()

        new_question = body.get('question', None)
        new_answer = body.get('answer', None)
        new_difficulty = body.get('difficulty', None)
        new_category = body.get('category', None)


        try:
            question = Question(
                question = new_question,
                answer = new_answer,
                difficulty = new_difficulty,
                category = new_category
            )
            question.insert()

            selection = Question.query.order_by(Question.id).all()
            current_questions = paginate_questions(request, selection)

            current_category = Category.query.filter(Category.id==current_questions[-1]['category']).first()
            if current_category is None:
                abort(404)


            return jsonify({
                'success': True,
                'status': 200,
                'created': question.id,
                'category': current_category.type,
                'questions': [{
                    'question': question['question'],
                    'answer': question['answer'],
                    'difficulty': question['difficulty']
                    } for question in current_questions]
            })
        except:
            abort(422)

    """
    @DONE:
    Create a POST endpoint to get questions based on a search term.
    It should return any questions for whom the search term
    is a substring of the question.

    TEST: Search by any phrase. The questions list will update to include
    only question that include that string within their question.
    Try using the word "title" to start.
    """
    @app.route('/questions', methods=['POST'])
    def search_questions():
        body = request.get_json()
        search_term = body.get('searchTerm', None)

        try:
            selection = Question.query.order_by(Question.id).filter(
                Question.question.ilike("%{}%".format(search_term))
            ).all()
            current_questions = paginate_questions(request, selection)

            if len(current_questions) > 0:
                current_category = Category.query.filter(Category.id==current_questions[-1]['category']).one().type
            else:
                current_category = ''

        except:
            abort(422)
        
        return jsonify({
            'success': True,
            'status': 200, 
            'current_category': current_category,
            'questions': [{
                'id': question['id'],
                'question': question['question'],
                'answer': question['answer'],
                'difficulty': question['difficulty'],
                'category': question['category'],
            } for question in current_questions],
            'totalQuestions': len(selection),
        })


    """
    @DONE:
    Create a GET endpoint to get questions based on category.

    TEST: In the "List" tab / main screen, clicking on one of the
    categories in the left column will cause only questions of that
    category to be shown.
    """
    @app.route('/categories/<int:category_id>/questions')
    def get_category_questions(category_id):
        current_category = Category.query.filter(Category.id==category_id).one()
        if current_category is None:
            abort(404)

        questions = Question.query.order_by(Question.id).filter(Question.category==category_id).all()
        if len(questions) == 0:
            abort(404)
            
        current_questions = paginate_questions(request, selection=questions)
        return jsonify({
            'success': True,
            'status': 200,
            'current_category': current_category.type,
            'totalQuestions': len(questions),
            'questions': [{
                'question': question['question'],
                'answer': question['answer'],
                'difficulty': question['difficulty']
                } for question in current_questions]
            })

    """
    @DONE:
    Create a POST endpoint to get questions to play the quiz.
    This endpoint should take category and previous question parameters
    and return a random questions within the given category,
    if provided, and that is not one of the previous questions.

    TEST: In the "Play" tab, after a user selects "All" or a category,
    one question at a time is displayed, the user is allowed to answer
    and shown whether they were correct or not.
    """
    @app.route('/quizzes', methods=['POST'])
    def create_quiz():
        body = request.get_json()

        previous_questions = body.get('previous_questions', [])
        quiz_category = body.get('quiz_category', None)
        
        if quiz_category['id'] != 0:
            category = Category.query.filter(Category.id==quiz_category['id']).one_or_none()
            if not category:
                abort(404)

            category_id =  category.id
            current_question = Question.query.order_by(func.random()).filter(
                    (Question.category == category_id),
                    (Question.id.notin_(previous_questions))
                    ).first()
            
        else:
            try:   
                    category_id = None
                    current_question = Question.query.order_by(func.random()).filter(
                        (Question.id.notin_(previous_questions))
                        ).first()
            except:
                abort(422)
        if current_question:
            return jsonify({
                'success': True,
                'status': 200,
                'question': {
                    'id': current_question.id,
                    'question': current_question.question,
                    'answer': current_question.answer,
                    'difficulty': current_question.difficulty,
                    'category_id': category_id
                    }
                })
        else:
            return jsonify({
                'success': True,
                'status': 200,
                'question': None
            })

        

    """
    @DONE:
    Create error handlers for all expected errors
    including 404 and 422.
    """
    @app.errorhandler(404)
    def not_found(error):
        return (
            jsonify({"success": False, "error": 404, "message": "resource not found"}),
            404,
        )

    @app.errorhandler(422)
    def unprocessable(error):
        return (
            jsonify({"success": False, "error": 422, "message": "unprocessable", "py_message": f"{error}"}),
            422,
        )

    return app

