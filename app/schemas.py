from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class TicketCreate(BaseModel):
    title: str
    description: str   