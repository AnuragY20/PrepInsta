from collections import defaultdict

from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.core.security import get_current_user

router = APIRouter()


@router.get("/summary")
async def analytics_summary(current_user: dict = Depends(get_current_user)) -> dict:
    cursor = get_database().interviews.find({"user_id": current_user["id"]}).sort("created_at", 1)
    sessions = [doc async for doc in cursor]

    if not sessions:
        return {
            "average_score": 0,
            "sessions": 0,
            "streak": 0,
            "trend": [],
            "topic_scores": [],
            "weak_topics": [],
        }

    topic_totals: dict[str, list[int]] = defaultdict(list)
    trend = []
    for index, item in enumerate(sessions, start=1):
        topic_totals[item.get("topic", "General")].append(int(item.get("score", 0)))
        trend.append({"name": f"Run {index}", "score": int(item.get("score", 0))})

    topic_scores = [
        {"topic": topic, "score": round(sum(scores) / len(scores))}
        for topic, scores in topic_totals.items()
    ]
    average_score = round(sum(item["score"] for item in trend) / len(trend))
    weak_topics = sorted(topic_scores, key=lambda item: item["score"])[:3]
    return {
        "average_score": average_score,
        "sessions": len(sessions),
        "streak": min(len(sessions), 14),
        "trend": trend[-12:],
        "topic_scores": sorted(topic_scores, key=lambda item: item["score"], reverse=True),
        "weak_topics": weak_topics,
    }
