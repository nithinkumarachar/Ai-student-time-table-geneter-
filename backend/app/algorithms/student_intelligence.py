from datetime import date


def _get(item, key, default=None):
    if isinstance(item, dict):
        return item.get(key, default)
    return getattr(item, key, default)


def analyze_student_performance(subjects, tasks, today=None):
    today = today or date.today()
    recommendations = []

    total = len(tasks)
    completed = sum(_get(t, "status") == "completed" for t in tasks)
    missed = sum(_get(t, "status") == "missed" for t in tasks)
    planned = sum(_get(t, "status") == "planned" for t in tasks)

    completion_rate = round(completed / total * 100, 1) if total else 0
    missed_rate = round(missed / total * 100, 1) if total else 0

    if not subjects:
        recommendations.append({
            "type": "getting_started",
            "severity": "info",
            "title": "Add your subjects",
            "message": "Add your subjects and exam dates to receive a personal study analysis.",
            "action": "Add your first subject",
        })

    if total == 0 and subjects:
        recommendations.append({
            "type": "start_tracking",
            "severity": "info",
            "title": "Start tracking study sessions",
            "message": "Generate a study plan and record completed or missed sessions to identify your study patterns.",
            "action": "Generate a study plan",
        })

    if total >= 4 and completion_rate < 50:
        recommendations.append({
            "type": "workload",
            "severity": "warning",
            "title": "Make your study workload manageable",
            "message": f"You completed {completed} of {total} recorded tasks. Try shorter sessions and a smaller daily target.",
            "action": "Reduce daily study minutes",
        })

    if total >= 3 and missed_rate >= 30:
        recommendations.append({
            "type": "consistency",
            "severity": "warning",
            "title": "Improve study consistency",
            "message": f"{missed} of your {total} recorded tasks were missed. Reschedule missed work and avoid overloading individual days.",
            "action": "Reschedule missed tasks",
        })

    if total >= 3 and (completion_rate < 50 or missed_rate >= 30):
        recommendations.append({
            "type": "recovery_plan",
            "severity": "warning",
            "title": "Restart with manageable study sessions",
            "message": "Your recent study completion is low. Start with shorter sessions and gradually increase your workload as consistency improves.",
            "action": "Start with 25-minute sessions",
        })

    subject_insights = []

    for subject in subjects:
        subject_id = _get(subject, "id")
        name = _get(subject, "name", "Subject")
        total_chapters = _get(subject, "total_chapters", 0) or 0
        completed_chapters = _get(subject, "completed_chapters", 0) or 0
        exam_date = _get(subject, "exam_date")

        progress = round(
            completed_chapters / total_chapters * 100, 1
        ) if total_chapters else 0

        remaining = max(total_chapters - completed_chapters, 0)
        days_left = (exam_date - today).days if exam_date else None

        related = [
            task for task in tasks
            if _get(task, "subject_id") == subject_id
        ]
        subject_missed = sum(
            _get(task, "status") == "missed" for task in related
        )

        exam_risk = (
            40 if days_left is not None and 0 <= days_left <= 7
            else 30 if days_left is not None and 0 <= days_left <= 14
            else 20 if days_left is not None and 0 <= days_left <= 30
            else 0
        )
        syllabus_risk = round(remaining / total_chapters * 40) if total_chapters else 0
        consistency_risk = min(subject_missed * 10, 20)
        risk_score = min(exam_risk + syllabus_risk + consistency_risk, 100)
        risk_level = "high" if risk_score >= 70 else "moderate" if risk_score >= 40 else "low"

        subject_insights.append({
            "risk_score": risk_score,
            "risk_level": risk_level,
            "subject_id": subject_id,
            "subject": name,
            "syllabus_progress": progress,
            "remaining_chapters": remaining,
            "days_until_exam": days_left,
            "missed_tasks": subject_missed,
        })

        if days_left is not None and 0 <= days_left <= 14 and remaining > 0:
            recommendations.append({
                "type": "exam_readiness",
                "severity": "high" if days_left <= 7 else "warning",
                "title": f"Prepare for {name}",
                "message": f"Your exam is in {days_left} days and {remaining} chapters remain. Prioritize revision of the unfinished syllabus.",
                "action": f"Schedule {name} revision",
            })

        elif days_left is not None and days_left < 0 and remaining > 0:
            recommendations.append({
                "type": "exam_overdue",
                "severity": "warning",
                "title": f"Review your {name} exam plan",
                "message": f"The exam date has passed, but {remaining} chapters are still marked unfinished. Update the exam date or syllabus status.",
                "action": "Update subject details",
            })

        if total_chapters >= 3 and progress < 30 and (
            days_left is None or days_left > 14
        ):
            recommendations.append({
                "type": "syllabus_progress",
                "severity": "warning",
                "title": f"Build progress in {name}",
                "message": f"Only {progress}% of this syllabus is complete. Break the remaining {remaining} chapters into smaller study sessions.",
                "action": f"Plan {name} study sessions",
            })

        if subject_missed >= 2:
            recommendations.append({
                "type": "subject_consistency",
                "severity": "warning",
                "title": f"Adjust your {name} sessions",
                "message": f"You have missed {subject_missed} sessions for {name}. Try shorter sessions at a more realistic time.",
                "action": f"Reschedule {name} sessions",
            })

    return {
        "analysis_type": "rule_based",
        "total_tasks": total,
        "completed_tasks": completed,
        "missed_tasks": missed,
        "planned_tasks": planned,
        "completion_rate": completion_rate,
        "missed_rate": missed_rate,
        "recommendation_count": len(recommendations),
        "recommendations": recommendations,
        "subjects": subject_insights,
    }
