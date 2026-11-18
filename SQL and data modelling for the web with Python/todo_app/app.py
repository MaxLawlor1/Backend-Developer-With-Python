from flask import Flask, render_template, request, jsonify, url_for, redirect, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = 'postgresql://postgres:postgres@localhost:5432/example'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

migrate.init_app(app, db)

# ===================== DB =====================

class Todo(db.Model):
    __tablename__ = 'todos'
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(), nullable=False)
    completed = db.Column(db.Boolean, nullable=False, default=False)
    list_id = db.Column(db.Integer, db.ForeignKey('lists.id'), nullable=False)

    def __repr__(self):
        return f"Thing {self.id}: {self.description}"

class TodoList(db.Model):
    __tablename__ = 'lists'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(), nullable=False)
    todos = db.relationship('Todo', backref='list', lazy=True)

    def __repr__(self):
        return f"List {self.id}: {self.name}"

with app.app_context():
    db.create_all()

# ===================== APP =====================

@app.route('/')
def index():
    # return render_template('index.html', data=Todo.query.order_by('id').all())
    return redirect(url_for('get_lists', list_id=1))

@app.route('/lists/<list_id>')
def get_lists(list_id):
    return render_template(
        'index.html', 
        all_lists=TodoList.query.order_by(TodoList.id).all(),
        current_list=db.session.get(TodoList, list_id),
        todos=Todo.query.filter_by(list_id=int(list_id)).order_by(Todo.id).all(),
    )

@app.route('/todos/create', methods=['POST'])
def create_todo():
    err = False
    try:
        description = request.get_json()['description']
        list_id = request.get_json()['list_id']
        todo = Todo()
        todo.description = description
        todo.list_id = list_id
        db.session.add(todo)
        db.session.commit()
    except:
        err = not(err)
        db.session.rollback()
    finally:
        db.session.close()
    if not err:
        return jsonify({
            'description': description
        })
    else:
        abort(502)
         
@app.route('/todos/<todo_id>/update', methods=['POST'])
def update_todo(todo_id):
    try:
        todo = db.session.get(Todo, todo_id)
        todo.completed = not(todo.completed)
        db.session.commit()
    except:
        db.session.rollback()
    finally:
        db.session.close()
    return redirect(url_for('index'))

@app.route('/todos/<todo_id>/delete', methods=['DELETE'])
def delete_todo(todo_id):
    try:
        todo = db.session.get(Todo, todo_id)
        db.session.delete(todo)
        db.session.commit()
    except:
        db.session.rollback()
        return jsonify({'success': False})
    finally:
        db.session.close()
    return jsonify({'success': True})

@app.route('/lists/<list_id>/delete', methods=['DELETE'])
def delete_list(list_id):
    try:
        list = db.session.get(TodoList, list_id)
        db.session.delete(list)
        db.session.commit()
    except:
        db.session.rollback()
        return jsonify({'success': False})
    finally:
        db.session.close()
    return jsonify({'success': True})

@app.route('/lists/create', methods=['POST'])
def create_list():
    err = False
    try:
        name = request.get_json()['name']
        list = TodoList()
        list.name = name
        db.session.add(list)
        db.session.commit()
    except:
        err = not(err)
        db.session.rollback()
    finally:
        db.session.close()
    if not err:
        return jsonify({
            'name': name
        })
    else:
        abort(502)


if __name__ == '__main__':
    app.debug = True
    app.run(host='0.0.0.0')