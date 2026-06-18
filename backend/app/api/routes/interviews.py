from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.core.security import get_current_user
from app.models.mongo import serialize_doc
from app.schemas.interview import AnswerSubmission, EvaluationResponse, InterviewQuestion, QuestionRequest
from app.services.gemini import gemini_service
from app.services.interview_quality import evaluate_answer_quality

router = APIRouter()


@router.post("/questions", response_model=list[InterviewQuestion])
async def generate_questions(payload: QuestionRequest, current_user: dict = Depends(get_current_user)) -> list[dict]:
    return await gemini_service.generate_questions(payload.role, payload.topics, payload.difficulty, payload.count)


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_answer(payload: AnswerSubmission, current_user: dict = Depends(get_current_user)) -> dict:
    role = current_user.get("target_role", "Interview Practice")
    quality = evaluate_answer_quality(payload.question, payload.answer, payload.topic, role)
    if quality.valid:
        evaluation = await gemini_service.evaluate_answer(payload.question, payload.answer, payload.topic, role)
        evaluation["valid"] = True
        evaluation["relevance"] = round(quality.relevance, 2)
        evaluation["coherence"] = round(quality.coherence, 2)
    else:
        evaluation = {
            "valid": False,
            "score": 0,
            "feedback": "This response does not appear to meaningfully answer the interview question. Please provide a meaningful answer.",
            "strengths": [],
            "improvements": quality.reasons or ["Please provide a meaningful answer."],
            "topic": payload.topic,
            "relevance": round(quality.relevance, 2),
            "coherence": round(quality.coherence, 2),
            "category_scores": {
                "technical_accuracy": 0,
                "communication": 0,
                "depth": 0,
                "tradeoff_awareness": 0,
                "role_alignment": 0,
            },
        }
    doc = {
        "user_id": current_user["id"],
        "role": role,
        "question": payload.question,
        "answer": payload.answer,
        "topic": payload.topic,
        "difficulty": payload.difficulty,
        "valid": evaluation["valid"],
        "relevance": evaluation.get("relevance"),
        "coherence": evaluation.get("coherence"),
        "category_scores": evaluation.get("category_scores"),
        "score": evaluation["score"],
        "feedback": evaluation["feedback"],
        "strengths": evaluation["strengths"],
        "improvements": evaluation["improvements"],
        "created_at": datetime.now(timezone.utc),
    }
    await get_database().interviews.insert_one(doc)
    return evaluation


@router.get("/history")
async def practice_history(current_user: dict = Depends(get_current_user)) -> list[dict]:
    cursor = get_database().interviews.find({"user_id": current_user["id"]}).sort("created_at", -1).limit(50)
    return [serialize_doc(doc) async for doc in cursor]
