# MSME Pipeline Scheduling Assessment Starter

This workspace contains a defensible starter structure for the ScoreMe MSME
Pipeline Scheduling assignment.


## Files

- `report_template.md` - labelled report skeleton for Tasks 1-7.
- `scheduler.py` - data model, feasibility checker, penalty helpers, and a
  placeholder for your scheduling algorithm.
- `run.py` - CLI entry point for generated or JSON input instances.
- `instance_generator.py` - the provided generator, kept separate.
- `tests/test_scheduler.py` - unit-test skeletons for the required edge cases.

## Run

Generate and solve an instance:

```powershell
python run.py --n 8 --K 3 --density 0.3 --seed 1
```

Solve from a JSON file:

```powershell
python run.py --input path\to\instance.json
```

Run tests:

```powershell
python -m unittest discover -s tests
```

## Your Main TODOs

1. Implement `schedule_instance()` in `scheduler.py`.
2. Fill in the proof, algorithm rationale, and bound in `report_template.md`.
3. Run all nine benchmark commands from the brief.
4. Add your real results, charts, and personal design journal.
