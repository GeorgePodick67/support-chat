from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

class SessionOut(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class MessageCreate(BaseModel):
    session_id: int = Field(..., gt=0)
    text: str = Field(..., min_length=1, max_length=1000)

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Сообщение не может быть пустым")
        return v.strip()

class MessageOut(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ChatMessageResponse(BaseModel):
    user_message: MessageOut
    bot_message: MessageOut

