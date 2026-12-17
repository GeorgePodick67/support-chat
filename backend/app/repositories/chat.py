from sqlalchemy.orm import Session as DBSession
from app.models.chat import Message, Session

def create_chat_session(db: DBSession, user_id: int) -> Session:
    chat_session = Session(user_id=user_id)
    db.add(chat_session)
    db.commit()
    db.refresh(chat_session)
    return chat_session

def get_session_by_id(db: DBSession, session_id: int) -> Session | None:
    return db.query(Session).filter(Session.id == session_id).first()

def get_session_history(db: DBSession, session_id: int) -> list[Message]:
    return db.query(Message).filter(Message.session_id == session_id).order_by(Message.id.asc()).all()

def save_message(db: DBSession, session_id: int, sender: str, text: str) -> Message:
    msg = Message(session_id=session_id, sender=sender, text=text)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg
