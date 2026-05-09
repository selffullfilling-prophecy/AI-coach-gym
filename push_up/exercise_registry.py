from app.exercises.push_up import exercise_registry as _module
import sys

sys.modules[__name__] = _module
