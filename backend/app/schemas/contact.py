from pydantic import BaseModel, EmailStr, Field


class ContactMessageCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(min_length=12, max_length=3000)


class ContactMessagePublic(BaseModel):
    id: str
    name: str
    email: EmailStr
    message: str
    status: str
    created_at: str


class ContactMessageResponse(BaseModel):
    id: str
    status: str = "received"
    message: str
