from marshmallow import Schema, fields, validate, validates_schema, ValidationError


class ExerciseSchema(Schema):
    """Validates and serializes exercises, including the workouts they appear in."""

    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    category = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    equipment_needed = fields.Bool(load_default=False)
    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=('exercise',))),
        dump_only=True)


class WorkoutSchema(Schema):
    """Validates and serializes workouts, including their exercises."""

    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1, max=600))
    notes = fields.Str(load_default=None, allow_none=True, validate=validate.Length(max=1000))
    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=('workout',))),
        dump_only=True)


class WorkoutExerciseSchema(Schema):
    """Validates reps/sets/duration when adding an exercise to a workout."""

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(load_default=None, allow_none=True, validate=validate.Range(min=1))
    sets = fields.Int(load_default=None, allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(load_default=None, allow_none=True,
                                  validate=validate.Range(min=1))
    exercise = fields.Nested(
        ExerciseSchema(only=('id', 'name', 'category', 'equipment_needed')), dump_only=True)
    workout = fields.Nested(
        WorkoutSchema(only=('id', 'date', 'duration_minutes', 'notes')), dump_only=True)

    @validates_schema
    def require_reps_or_duration(self, data, **kwargs):
        if data.get('reps') is None and data.get('duration_seconds') is None:
            raise ValidationError('Provide reps or duration_seconds.', 'reps')
