def score_schedule(schedule):
    score = 100
    subject_days = {}

    for entry in schedule:
        subject = entry["subject"]
        day = entry["day"]

        subject_days.setdefault(subject, [])

        if day in subject_days[subject]:
            score -= 10

        subject_days[subject].append(day)

    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            first = schedule[i]
            second = schedule[j]

            if first["day"] != second["day"]:
                continue

            overlap = (
                first["start"] < second["end"]
                and first["end"] > second["start"]
            )

            if overlap:
                score -= 20

    score = max(0, score)

    return {
        "score": score,
        "total_classes": len(schedule),
        "quality": (
            "Excellent" if score >= 90
            else "Good" if score >= 70
            else "Needs improvement"
        )
    }
