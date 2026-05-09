from datetime import datetime
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str
    full_name: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str

    class Config:
        from_attributes = True


class TicketCreate(BaseModel):
    title: str
    description: str
    priority: str = "medium"


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True


class TicketSummaryOut(BaseModel):
    total: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
