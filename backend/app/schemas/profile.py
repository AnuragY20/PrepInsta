from pydantic import BaseModel, EmailStr


class ProfileUpdate(BaseModel):
    name: str | None = None
    role: str | None = None
    target_role: str | None = None
    bio: str | None = None
    location: str | None = None
    website: str | None = None


class ProfilePublic(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str = "Candidate"
    target_role: str | None = None
    bio: str | None = None
    location: str | None = None
    website: str | None = None
    avatar_url: str | None = None
