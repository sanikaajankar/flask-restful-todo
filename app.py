import os
from flask import Flask
from flask_restful import Api, Resource, reqparse
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restful_todos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
api = Api(app)

class Task(db.Model):
    """SQLite database model representing a to-do task."""
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "completed": self.completed}

with app.app_context():
    db.create_all()

task_parser = reqparse.RequestParser()
task_parser.add_argument('title', type=str, required=False, help='Task title')
task_parser.add_argument('completed', type=bool, required=False, help='Completion status')

class TaskListResource(Resource):
    """Resource handling GET (list all) and POST (create) on /api/tasks."""
    def get(self):
        tasks = Task.query.order_by(Task.id.asc()).all()
        return {"tasks": [task.to_dict() for task in tasks]}, 200

    def post(self):
        args = task_parser.parse_args()
        title = (args.get('title') or '').strip()
        if not title or len(title) > 200:
            return {"error": "Valid 'title' (1-200 characters) is required"}, 400
        try:
            task = Task(title=title, completed=bool(args.get('completed', False)))
            db.session.add(task)
            db.session.commit()
            return {"message": "Task created", "task": task.to_dict()}, 201
        except SQLAlchemyError:
            db.session.rollback()
            return {"error": "Database error while creating task"}, 500

class TaskResource(Resource):
    """Resource handling GET, PUT (update), and DELETE on /api/tasks/<int:task_id>."""
    def get(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return {"error": "Task not found"}, 404
        return {"task": task.to_dict()}, 200

    def put(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return {"error": "Task not found"}, 404
        args = task_parser.parse_args()
        if args.get('title') is not None:
            title = args['title'].strip()
            if not title or len(title) > 200:
                return {"error": "Valid 'title' (1-200 characters) is required"}, 400
            task.title = title
        if args.get('completed') is not None:
            task.completed = bool(args['completed'])
        try:
            db.session.commit()
            return {"message": "Task updated", "task": task.to_dict()}, 200
        except SQLAlchemyError:
            db.session.rollback()
            return {"error": "Database error while updating task"}, 500

    def delete(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return {"error": "Task not found"}, 404
        try:
            db.session.delete(task)
            db.session.commit()
            return {"message": "Task deleted"}, 200
        except SQLAlchemyError:
            db.session.rollback()
            return {"error": "Database error while deleting task"}, 500

api.add_resource(TaskListResource, '/api/tasks')
api.add_resource(TaskResource, '/api/tasks/<int:task_id>')

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', '0') == '1')
