# Workout Tracker API

A Flask, SQLAlchemy and Marshmallow backend for a personal-trainer workout app. It tracks workouts, reusable exercises, and the sets, reps or duration of each exercise within a workout.

## Installation
```bash
git clone https://github.com/ckyalo-dev/SUMMATIVE-LAB-2-MODULE-5.git
cd SUMMATIVE-LAB-2-MODULE-5
pipenv install
pipenv shell
cd server
export FLASK_APP=app.py
flask db upgrade head
python seed.py
```

## Run
```bash
cd server
flask run --port 5555
```
The API is served at http://127.0.0.1:5555.

## Models
- **Exercise:** name (unique), category, equipment_needed
- **Workout:** date, duration_minutes, notes
- **WorkoutExercise** (join table): workout_id, exercise_id, reps, sets, duration_seconds

A workout has many exercises through WorkoutExercise, and an exercise has many workouts through it.

## Validations
- **Table constraints:** unique exercise name; non-blank exercise name; duration_minutes > 0; reps, sets and duration_seconds > 0 when given; reps or duration_seconds required.
- **Model validations:** non-blank name, positive integer duration, reps, sets and duration_seconds.
- **Schema validations:** required fields, length and range limits, valid date format, reps or duration_seconds required.

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/workouts` | List all workouts |
| GET | `/workouts/<id>` | Show one workout with its exercises and their reps, sets and duration |
| POST | `/workouts` | Create a workout (`date`, `duration_minutes`, `notes`) |
| DELETE | `/workouts/<id>` | Delete a workout and its WorkoutExercises |
| GET | `/exercises` | List all exercises |
| GET | `/exercises/<id>` | Show one exercise with the workouts it appears in |
| POST | `/exercises` | Create an exercise (`name`, `category`, `equipment_needed`) |
| DELETE | `/exercises/<id>` | Delete an exercise and its WorkoutExercises |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout (`reps`, `sets`, `duration_seconds`) |

Invalid data returns `400` with an error message, and a missing record returns `404`.

## Example
```bash
curl -X POST localhost:5555/workouts -H 'Content-Type: application/json' \
  -d '{"date":"2026-12-10","duration_minutes":40,"notes":"Upper body"}'
```

## Tests
```bash
cd server
python -m pytest tests -v
```
