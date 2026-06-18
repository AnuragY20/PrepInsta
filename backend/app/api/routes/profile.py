from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.core.security import get_current_user
from app.models.mongo import object_id
from app.schemas.profile import ProfilePublic, ProfileUpdate

router = APIRouter()


def to_profile(user: dict) -> ProfilePublic:
    return ProfilePublic(
        id=str(user.get("id") or user["_id"]),
        name=user["name"],
        email=user["email"],
        role=user.get("role", "Candidate"),
        target_role=user.get("target_role"),
        bio=user.get("bio"),
        location=user.get("location"),
        website=user.get("website"),
        avatar_url=user.get("avatar_url"),
    )


@router.get("", response_model=ProfilePublic)
async def get_profile(current_user: dict = Depends(get_current_user)) -> ProfilePublic:
    return to_profile(current_user)


@router.put("", response_model=ProfilePublic)
async def update_profile(payload: ProfileUpdate, current_user: dict = Depends(get_current_user)) -> ProfilePublic:
    updates = {key: value for key, value in payload.model_dump().items() if value is not None}
    if updates:
        await get_database().users.update_one({"_id": object_id(current_user["id"])}, {"$set": updates})
    user = await get_database().users.find_one({"_id": object_id(current_user["id"])})
    return to_profile(user)
