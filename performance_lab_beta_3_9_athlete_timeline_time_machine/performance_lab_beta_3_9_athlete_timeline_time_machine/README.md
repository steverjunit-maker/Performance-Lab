# Performance Lab Beta 3.9.5 — Recommended Workout Sport Sync

This revision fixes the Intelligence Dashboard handoff so the selected Ride or Run choice always activates the matching Workout Builder sport tab before the recommended workout is generated.

# Performance Lab Beta 3.9.2.2 — Intelligence Dashboard Reliability Fix

The home briefing now loads independently and cannot be blocked by a failure in a deep athlete-view renderer or non-critical API.

# Performance Lab Beta 3.4 — Performance Prediction V2

## Beta 3.3 additions

- Explainable daily coaching briefing driven by Recovery Engine V2, Periodization, Adaptation, Goals, and Predictions.
- Session recommendation with intensity, confidence, alternatives, and explicit stop rules.
- Warm-up decision gate that can downgrade the planned session when RPE, HR response, or movement quality are abnormal.
- Cross-engine conflict detection, including global-vs-local readiness disagreements.
- Conditional weekly coaching agenda rather than a fake fixed calendar.
- Post-session review questions and a next-session recovery rule.
- Coach Engine V2 surfaces on Athlete Hub, Performance Trends, and Monthly Reports.

## Preserved architecture

Engine V2, Athlete Hub, Workout Intelligence V2, Monthly Reports, Observation Engine, Fusion Engine, Athlete Memory, Adaptive Planning, Plan Feedback, Physiology Model, and Recovery Engine V2 remain in place.

## Run

Windows: double-click `run.bat`.

macOS/Linux: run `./run.sh`.

- Evolving athlete archetype and eight scored traits
- Evidence, confidence, trajectory and trainability per trait
- Strength and development-priority ranking
- Direct translation into coaching guidance
- Explicitly a training phenotype, not a literal genetic assessment


## Beta 3.4 — Performance Prediction V2
Adds bounded 30/60/90-day forecasts for FTP, 5K, weight, body fat, and readiness. Every forecast includes confidence, uncertainty ranges, assumptions, three scenarios, trajectory, and an estimated goal date when supported by the current trend.

## Beta 3.5.1 — Workout Builder V1

Adds an adaptive cycling workout builder powered by Recovery Engine V2, Coach Engine V2, Athlete DNA, Performance Prediction, and the existing planning architecture. Open **Workout Builder** in the sidebar to select workout type, duration, and FTP, inspect every step, and download a real Zwift `.zwo` file. Five current engine-generated examples are also included in `generated_workouts/`.


## Beta 3.5.5 reliability revision
The Workout Builder now initializes from an embedded five-workout library before any API calls. Build, preview, and ZWO export therefore work even when another analytics endpoint fails or the page is opened without the local server. Live API data replaces the fallback automatically when available.


## Beta 3.5.5 — Dual-Sport Workout Builder
The Workout Builder now supports native Cycling and Running modes. Running exports use `<sportType>run</sportType>` and `<durationType>time</durationType>`, with intensity expressed relative to threshold pace. Use the sport selector at the top of the Builder page.

## Beta 3.6.1 — Flexible Permanent Workout Import

Open **Workout Intelligence** and use the new **FIT + ZWO Import & Matching** panel.

1. Select the planned `.zwo` workout.
2. Select the completed `.fit` activity.
3. Enter running threshold pace or cycling FTP.
4. Click **Import & analyze**.

The app stores the pair locally under `imports/matched_pairs`, detects cycling or running from the ZWO, aligns planned phases with the FIT record stream, and reports execution score, target compliance, completion, HR drift, cadence stability, phase-level results, and a planned-versus-actual graph.


## Permanent Workout Library
Every FIT + ZWO pair imported through the app is copied into `imports/matched_pairs/<workout-id>/`, analyzed, and indexed in `data/workout_library.json`. Back up the whole Performance Lab folder to preserve the database and original source files.


### Beta 3.6.1 revision
- FIT-only permanent imports for outdoor rides, runs, races, and free activities
- Optional athlete notes saved with every workout record
- Strong success, loading, and failure confirmation states
- Structured ZWO + FIT matching remains available


## Beta 3.7.1 Interactive Calendar
Adds a clickable calendar combining permanent workouts, user-created planned workouts, recovery, sleep, body composition, and athlete notes. Planned sessions persist in `data/calendar_plans.json`.


## Beta 3.7.1 addition
The Calendar recovery card now includes daily calories burned from the Whoop physiological-cycle dataset. Missing calorie values display as unavailable rather than being estimated.


## Beta 3.9 Performance Intelligence Dashboard

The Athlete Hub is now led by a daily intelligence dashboard that combines Recovery Engine V2, Coach Engine V2, the Interactive Calendar, Performance Prediction, Athlete DNA, and Goal Engine data. It presents the recommended session, readiness systems, guardrails, fallback options, calendar context, 90-day trajectory, goal momentum, decision evidence, and cross-engine conflicts in one prioritized view. The prior detailed Athlete Hub remains available below as the deep evidence layer.


## Beta 3.9.2 — Recommended Workout Handoff
The Intelligence Dashboard Build recommended workout action now asks whether the session is a ride or run, then opens Workout Builder with the latest coach-recommended workout type, duration, FTP or threshold pace, and generated profile already applied.


## Beta 3.9 — Background Intelligence Engine

- Builds Recovery, Coach, Prediction, Athlete DNA, Fusion, Planning, Physiology, Calendar, and Library intelligence in a background worker.
- Saves the validated cache to `data/background_intelligence_cache.json`.
- Serves cached intelligence immediately on later app launches while a fresh rebuild runs.
- Automatically invalidates and refreshes after workout imports, library edits, calendar-plan changes, or watched data-file changes.
- Cache health is available at `/api/background-intelligence` and shown in the app header.

## Beta 3.9 — Athlete Timeline & Time Machine

Open **Athlete Timeline** from the left navigation to move through historically bounded monthly snapshots. The page includes a date slider, previous/next controls, automatic replay, historical Coach context, performance state, training load, Athlete DNA evolution, and an FTP/weight/recovery trajectory chart.

Historical intelligence is reconstructed from records available on or before each snapshot date. Estimated FTP, 5K, DNA, and coaching states are clearly labeled as retrospective model estimates rather than archived device readings.
