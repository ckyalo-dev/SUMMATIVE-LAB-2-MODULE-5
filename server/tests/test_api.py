import os
import sys

# Use a temporary in-memory database so the real app.db is never touched
os.environ['DATABASE_URI'] = 'sqlite:///:memory:'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from sqlalchemy.exc import IntegrityError

from app import app
from models import db, Exercise, Workout, WorkoutExercise


@pytest.fixture
def client():
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def make_records(client):
    exercise = client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'}).get_json()
    workout = client.post('/workouts', json={'date': '2026-12-01', 'duration_minutes': 30}).get_json()
    return exercise, workout


def test_model_validations():
    with pytest.raises(ValueError):
        Exercise(name='  ', category='Core')
    with pytest.raises(ValueError):
        Workout(duration_minutes=0)
    with pytest.raises(ValueError):
        WorkoutExercise(reps=-1)


def test_table_constraints(client):
    with pytest.raises(IntegrityError):
        db.session.execute(db.text(
            "INSERT INTO workouts (date, duration_minutes) VALUES ('2026-01-01', 0)"))
    db.session.rollback()
    with pytest.raises(IntegrityError):
        db.session.execute(db.text(
            "INSERT INTO workout_exercises (workout_id, exercise_id) VALUES (1, 1)"))
    db.session.rollback()


def test_schema_validation(client):
    assert client.post('/workouts', json={'date': 'bad', 'duration_minutes': 5}).status_code == 400
    assert client.post('/workouts', json={'date': '2026-12-01', 'duration_minutes': -5}).status_code == 400
    assert client.post('/exercises', json={'category': 'Core'}).status_code == 400


def test_duplicate_exercise_rejected(client):
    client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'})
    response = client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'})
    assert response.status_code == 400


def test_add_exercise_and_view(client):
    exercise, workout = make_records(client)
    url = f"/workouts/{workout['id']}/exercises/{exercise['id']}/workout_exercises"
    assert client.post(url, json={'sets': 3, 'reps': 10}).status_code == 201
    assert client.post(url, json={'sets': 3}).status_code == 400

    detail = client.get(f"/workouts/{workout['id']}").get_json()
    assert detail['workout_exercises'][0]['exercise']['name'] == 'Squat'
    assert detail['workout_exercises'][0]['reps'] == 10

    ex_detail = client.get(f"/exercises/{exercise['id']}").get_json()
    assert ex_detail['workout_exercises'][0]['workout']['id'] == workout['id']


def test_not_found(client):
    assert client.get('/workouts/999').status_code == 404
    assert client.get('/exercises/999').status_code == 404
    assert client.delete('/workouts/999').status_code == 404


def test_delete_cascades(client):
    exercise, workout = make_records(client)
    url = f"/workouts/{workout['id']}/exercises/{exercise['id']}/workout_exercises"
    client.post(url, json={'sets': 3, 'reps': 10})

    assert client.delete(f"/workouts/{workout['id']}").status_code == 204
    assert WorkoutExercise.query.count() == 0
    assert client.delete(f"/exercises/{exercise['id']}").status_code == 204
    assert client.get('/workouts').get_json() == []
