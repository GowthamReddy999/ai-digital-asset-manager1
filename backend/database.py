from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
import os
import datetime

os.makedirs("./db", exist_ok=True)

DATABASE_URL = "sqlite:///./db/assets.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_path = Column(String)
    file_type = Column(String)
    tags = Column(Text)  # Comma separated
    content_text = Column(Text, nullable=True) # Extracted text
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(String, default="default_user")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
