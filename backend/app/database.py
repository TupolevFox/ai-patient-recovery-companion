from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session
from fastapi import Request

class Base(DeclarativeBase):
    pass

def make_engine(url: str):
    options = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=options, pool_pre_ping=True)

def get_session(request: Request):
    with Session(request.app.state.engine) as session:
        yield session
