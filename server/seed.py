#!/usr/bin/env python3

from datetime import date

from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    # Reset data (join table first, because it depends on the other two)
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()

    squat = Exercise(name='Squat', category='Strength', equipment_needed=True)
    pushup = Exercise(name='Push-up', category='Strength', equipment_needed=False)
    plank = Exercise(name='Plank', category='Core', equipment_needed=False)
    run = Exercise(name='Treadmill Run', category='Cardio', equipment_needed=True)

    w1 = Workout(date=date(2026, 12, 1), duration_minutes=45, notes='Leg day')
    w2 = Workout(date=date(2026, 12, 3), duration_minutes=30, notes='Core and cardio')
    w3 = Workout(date=date(2026, 12, 5), duration_minutes=60)

    db.session.add_all([squat, pushup, plank, run, w1, w2, w3])
    db.session.flush()

    db.session.add_all([
        WorkoutExercise(workout=w1, exercise=squat, sets=4, reps=10),
        WorkoutExercise(workout=w1, exercise=plank, sets=3, duration_seconds=60),
        WorkoutExercise(workout=w2, exercise=plank, sets=3, duration_seconds=45),
        WorkoutExercise(workout=w2, exercise=run, duration_seconds=900),
        WorkoutExercise(workout=w3, exercise=pushup, sets=3, reps=15),
        WorkoutExercise(workout=w3, exercise=squat, sets=5, reps=5),
    ])
    db.session.commit()
    print('Seeded.')
