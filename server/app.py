import os

from flask import Flask, jsonify, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import ExerciseSchema, WorkoutSchema, WorkoutExerciseSchema

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True, exclude=('workout_exercises',))
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True, exclude=('workout_exercises',))
workout_exercise_schema = WorkoutExerciseSchema()


def error(message, status):
    return jsonify({'error': message}), status


@app.errorhandler(ValidationError)
def handle_validation_error(e):
    return jsonify({'errors': e.messages}), 400


@app.errorhandler(ValueError)
def handle_value_error(e):
    return error(str(e), 400)


@app.errorhandler(IntegrityError)
def handle_integrity_error(e):
    db.session.rollback()
    return error('Database constraint violated (e.g. duplicate name).', 400)


@app.get('/workouts')
def list_workouts():
    workouts = Workout.query.order_by(Workout.date).all()
    return jsonify(workouts_schema.dump(workouts)), 200


@app.get('/workouts/<int:id>')
def get_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error('Workout not found', 404)
    return jsonify(workout_schema.dump(workout)), 200


@app.post('/workouts')
def create_workout():
    data = workout_schema.load(request.get_json(silent=True) or {})
    workout = Workout(**data)
    db.session.add(workout)
    db.session.commit()
    return jsonify(workout_schema.dump(workout)), 201


@app.delete('/workouts/<int:id>')
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error('Workout not found', 404)
    db.session.delete(workout)  # cascade also removes its WorkoutExercises
    db.session.commit()
    return '', 204


@app.get('/exercises')
def list_exercises():
    exercises = Exercise.query.order_by(Exercise.name).all()
    return jsonify(exercises_schema.dump(exercises)), 200


@app.get('/exercises/<int:id>')
def get_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error('Exercise not found', 404)
    return jsonify(exercise_schema.dump(exercise)), 200


@app.post('/exercises')
def create_exercise():
    data = exercise_schema.load(request.get_json(silent=True) or {})
    exercise = Exercise(**data)
    db.session.add(exercise)
    db.session.commit()
    return jsonify(exercise_schema.dump(exercise)), 201


@app.delete('/exercises/<int:id>')
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error('Exercise not found', 404)
    db.session.delete(exercise)  # cascade also removes its WorkoutExercises
    db.session.commit()
    return '', 204


@app.post('/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises')
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    exercise = db.session.get(Exercise, exercise_id)
    if not workout or not exercise:
        return error('Workout or exercise not found', 404)
    data = workout_exercise_schema.load(request.get_json(silent=True) or {})
    we = WorkoutExercise(workout=workout, exercise=exercise, **data)
    db.session.add(we)
    db.session.commit()
    return jsonify(workout_exercise_schema.dump(we)), 201


if __name__ == '__main__':
    app.run(port=5555, debug=True)
