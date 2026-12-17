from datetime import date, timedelta


def _value(subject, key, default=None):
    if isinstance(subject, dict):
        return subject.get(key, default)
    return getattr(subject, key, default)


def calculate_priority(subject, today=None):
    today = today or date.today()

    difficulty = int(_value(subject, "difficulty", 3))
    total = int(_value(subject, "total_chapters", 0))
    completed = int(_value(subject, "completed_chapters", 0))
    exam_date = _value(subject, "exam_date")
    target = int(_value(subject, "weekly_target_minutes", 300))

    remaining = max(0, total - completed)

    score = 10 + difficulty * 5
    score += min(remaining * 2, 30)

    if exam_date:
        if isinstance(exam_date, str):
            exam_date = date.fromisoformat(exam_date)

        days_left = (exam_date - today).days

        if days_left < 0:
            score += 30
        elif days_left <= 3:
            score += 35
        elif days_left <= 7:
            score += 25
        elif days_left <= 14:
            score += 15

    score += min(target // 60, 10)

    return score


def generate_study_plan(
    subjects,
    start_date=None,
    days=7,
    daily_minutes=120,
    existing_tasks=None,
    performance_history=None,
):
    if days < 1 or days > 31:
        raise ValueError("Days must be between 1 and 31")

    if daily_minutes < 1 or daily_minutes > 720:
        raise ValueError("Daily study time must be between 1 and 720 minutes")

    history = list(performance_history or [])
    completed_count = sum(1 for task in history if _value(task, "status") == "completed")
    missed_count = sum(1 for task in history if _value(task, "status") == "missed")
    history_count = completed_count + missed_count

    if history_count >= 3 and completed_count / history_count < 0.5:
        daily_minutes = max(30, int(daily_minutes * 0.75))

    start_date = start_date or date.today()
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    if not subjects:
        return []

    subject_minutes = {}
    daily_minutes_used = {}
    missed_sessions = {}

    for task in existing_tasks or []:
        status = _value(task, "status", "planned")
        subject_id = _value(task, "subject_id")

        if status == "missed":
            missed_sessions[subject_id] = missed_sessions.get(subject_id, 0) + 1
            continue

        if status != "planned":
            continue

        task_date = _value(task, "scheduled_date")
        duration = int(_value(task, "duration_minutes", 0))

        if duration < 0:
            raise ValueError("Existing task duration cannot be negative")

        subject_minutes[subject_id] = subject_minutes.get(subject_id, 0) + duration
        daily_minutes_used[task_date] = daily_minutes_used.get(task_date, 0) + duration

    prepared = []

    for subject in subjects:
        target = int(_value(subject, "weekly_target_minutes", 300))
        total = int(_value(subject, "total_chapters", 0))
        completed = int(_value(subject, "completed_chapters", 0))

        if target < 0 or total < 0 or completed < 0:
            raise ValueError("Study targets and chapter counts cannot be negative")

        if completed > total:
            raise ValueError("Completed chapters cannot exceed total chapters")

        subject_id = _value(subject, "id")
        remaining_target = max(
            0, target - subject_minutes.get(subject_id, 0)
        )

        if remaining_target == 0 or (total > 0 and completed == total):
            continue

        exam_date = _value(subject, "exam_date")
        if isinstance(exam_date, str):
            exam_date = date.fromisoformat(exam_date)

        prepared.append({
            "subject_id": subject_id,
            "subject": _value(subject, "name", "Unnamed subject"),
            "exam_date": exam_date,
            "remaining": remaining_target,
            "priority": calculate_priority(subject, start_date) + min(missed_sessions.get(subject_id, 0) * 5, 20),
            "reason": (
                "Exam urgency, difficulty, chapter backlog and missed sessions"
            ),
        })

    plan = []

    for day_number in range(days):
        current_date = start_date + timedelta(days=day_number)
        capacity = max(
            0, daily_minutes - daily_minutes_used.get(current_date, 0)
        )

        while capacity > 0 and prepared:
            # Prioritize urgent subjects, but rotate the starting subject
            # each day so lower-priority subjects are not always neglected.
            prepared.sort(
                key=lambda item: item["priority"],
                reverse=True,
            )

            rotation = day_number % len(prepared)
            daily_order = prepared[rotation:] + prepared[:rotation]
            daily_order = [
                item for item in daily_order
                if item["exam_date"] is None or current_date < item["exam_date"]
            ]

            if not daily_order:
                break

            for item in daily_order:
                if capacity <= 0:
                    break

                if item["remaining"] <= 0:
                    continue

                if item["exam_date"] is not None and current_date >= item["exam_date"]:
                    continue

                duration = min(30, capacity, item["remaining"])

                plan.append({
                    "date": current_date.isoformat(),
                    "subject_id": item["subject_id"],
                    "subject": item["subject"],
                    "duration_minutes": duration,
                    "priority": item["priority"],
                    "reason": item["reason"],
                })

                item["remaining"] -= duration
                capacity -= duration

            prepared = [
                item for item in prepared
                if item["remaining"] > 0
            ]

    return plan
