extends "res://Tests/BayLevelCheck.gd"

# Water routes of the bay, both ways. Shared with BayWaterCheck.gd, so that run_checks.py can run them side by side.
func parts() -> Array:
	return ["Water"]

func routes() -> Array:
	return [0, 1, 4, 5]
