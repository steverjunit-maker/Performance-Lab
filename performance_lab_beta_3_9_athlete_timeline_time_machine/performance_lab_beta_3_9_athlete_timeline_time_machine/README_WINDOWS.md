# Windows

1. Extract the ZIP completely.
2. Double-click `run.bat` (do not open `app/index.html` directly).
3. Your browser opens at `http://localhost:8765`.

The Workout Builder also has an offline fallback, so templates and ZWO export remain usable even if an analytics API request fails.


## Beta 3.5.5 — Dual-Sport Workout Builder
The Workout Builder now supports native Cycling and Running modes. Running exports use `<sportType>run</sportType>` and `<durationType>time</durationType>`, with intensity expressed relative to threshold pace. Use the sport selector at the top of the Builder page.


## Permanent Workout Library
Every FIT + ZWO pair imported through the app is copied into `imports/matched_pairs/<workout-id>/`, analyzed, and indexed in `data/workout_library.json`. Back up the whole Performance Lab folder to preserve the database and original source files.


## Beta 3.7.1 Interactive Calendar
Adds a clickable calendar combining permanent workouts, user-created planned workouts, recovery, sleep, body composition, and athlete notes. Planned sessions persist in `data/calendar_plans.json`.


## Beta 3.7.1 addition
The Calendar recovery card now includes daily calories burned from the Whoop physiological-cycle dataset. Missing calorie values display as unavailable rather than being estimated.


## Beta 3.9.2 Performance Intelligence Dashboard

The Athlete Hub is now led by a daily intelligence dashboard that combines Recovery Engine V2, Coach Engine V2, the Interactive Calendar, Performance Prediction, Athlete DNA, and Goal Engine data. It presents the recommended session, readiness systems, guardrails, fallback options, calendar context, 90-day trajectory, goal momentum, decision evidence, and cross-engine conflicts in one prioritized view. The prior detailed Athlete Hub remains available below as the deep evidence layer.


## Beta 3.9.2 — Recommended Workout Handoff
The Intelligence Dashboard Build recommended workout action now asks whether the session is a ride or run, then opens Workout Builder with the latest coach-recommended workout type, duration, FTP or threshold pace, and generated profile already applied.


## Beta 3.9 — Background Intelligence Engine

- Builds Recovery, Coach, Prediction, Athlete DNA, Fusion, Planning, Physiology, Calendar, and Library intelligence in a background worker.
- Saves the validated cache to `data/background_intelligence_cache.json`.
- Serves cached intelligence immediately on later app launches while a fresh rebuild runs.
- Automatically invalidates and refreshes after workout imports, library edits, calendar-plan changes, or watched data-file changes.
- Cache health is available at `/api/background-intelligence` and shown in the app header.
