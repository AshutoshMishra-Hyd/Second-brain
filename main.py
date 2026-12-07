from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine(
    "sqlite:///second_brain.db",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Entry(Base):
    __tablename__ = "entries"
    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, default=1, nullable=False)
    type = Column(String, default="idea")
    text = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(engine)


class EntryIn(BaseModel):
    text: str
    type: str = "idea"


def to_dict(e):
    return {
        "id": e.id,
        "owner_id": e.owner_id,
        "type": e.type,
        "text": e.text,
        "created_at": e.created_at.isoformat(),
    }


app = FastAPI()


@app.get("/")
def home():
    return {"message": "Second Brain is alive"}


@app.post("/entries")
def add_entry(entry: EntryIn):
    with SessionLocal() as db:
        e = Entry(text=entry.text, type=entry.type)
        db.add(e)
        db.commit()
        db.refresh(e)
        return to_dict(e)


@app.get("/entries")
def list_entries(q: str | None = None):
    with SessionLocal() as db:
        query = db.query(Entry)
        if q:
            query = query.filter(Entry.text.ilike(f"%{q}%"))
        rows = query.order_by(Entry.created_at.desc()).all()
        return [to_dict(e) for e in rows]