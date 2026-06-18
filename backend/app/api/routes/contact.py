import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.config import settings
from app.core.database import get_database
from app.core.security import get_current_user
from app.models.mongo import serialize_doc
from app.schemas.contact import ContactMessageCreate, ContactMessagePublic, ContactMessageResponse

router = APIRouter()
logger = logging.getLogger(__name__)


def can_read_messages(user: dict) -> bool:
    email = str(user.get("email", "")).lower()
    role = str(user.get("role", "")).lower()
    return role in {"admin", "owner"} or email in settings.admin_emails or settings.ENVIRONMENT == "development"


@router.post("/messages", response_model=ContactMessageResponse, status_code=status.HTTP_201_CREATED)
async def create_contact_message(payload: ContactMessageCreate, request: Request) -> ContactMessageResponse:
    doc = {
        "name": payload.name.strip(),
        "email": payload.email.lower(),
        "message": payload.message.strip(),
        "status": "new",
        "source": "landing_page",
        "user_agent": request.headers.get("user-agent", "")[:300],
        "created_at": datetime.now(timezone.utc),
    }
    try:
        result = await get_database().contact_messages.insert_one(doc)
    except Exception as exc:
        logger.exception("Failed to store contact message for %s", payload.email)
        raise HTTPException(status_code=500, detail="Could not save your message. Please try again.") from exc

    return ContactMessageResponse(
        id=str(result.inserted_id),
        message="Message received. We will follow up shortly.",
    )


@router.get("/messages", response_model=list[ContactMessagePublic])
async def list_contact_messages(current_user: dict = Depends(get_current_user)) -> list[dict]:
    if not can_read_messages(current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

    cursor = get_database().contact_messages.find({}).sort("created_at", -1).limit(100)
    messages = []
    async for doc in cursor:
        serialized = serialize_doc(doc)
        if serialized and hasattr(serialized.get("created_at"), "isoformat"):
            serialized["created_at"] = serialized["created_at"].isoformat()
        messages.append(serialized)
    return messages
