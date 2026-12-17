from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.chat import ChatMessageResponse, MessageCreate, MessageOut, SessionOut
from app.repositories.chat import (
    create_chat_session,
    get_session_by_id,
    get_session_history,
    save_message,
)

router = APIRouter(prefix="/chat", tags=["Chat"])

def generate_bot_reply(user_text: str) -> str:
    text = user_text.lower()
    if "заказ" in text:
        return "Введите номер заказа (4-6 цифр), и я проверю его статус."
    if "возврат" in text:
        return "Возврат оформляется в течение 14 дней в личном кабинете."
    if "оператор" in text:
        return "Перевожу на оператора, ожидайте 1-2 минуты."
    return "Я получил ваше сообщение! Спросите про заказ, возврат или оператора."

@router.post("/session", response_model=SessionOut)
async def create_session(db: DBSession = Depends(get_db), user: User = Depends(get_current_user)):
    return create_chat_session(db, user.id)

@router.post("/message", response_model=ChatMessageResponse)
async def send_message(msg: MessageCreate, db: DBSession = Depends(get_db), user: User = Depends(get_current_user)):
    chat_session = get_session_by_id(db, msg.session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if chat_session.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой сессии")

    user_msg = save_message(db, msg.session_id, "user", msg.text)
    reply_text = generate_bot_reply(msg.text)
    bot_msg = save_message(db, msg.session_id, "bot", reply_text)
    return {"user_message": user_msg, "bot_message": bot_msg}

@router.get("/history/{session_id}", response_model=list[MessageOut])
async def history(session_id: int, db: DBSession = Depends(get_db), user: User = Depends(get_current_user)):
    chat_session = get_session_by_id(db, session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if chat_session.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к истории этой сессии")
    return get_session_history(db, session_id)
