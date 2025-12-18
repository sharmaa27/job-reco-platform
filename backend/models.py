from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///jobs.db"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True)
    password_hash = Column(String(200))          # 👈 NEW
    skills = Column(Text)                        # "python, flask, react"
    experience_level = Column(String(50))        # "fresher", etc.
    preferred_location = Column(String(100))
    preferred_role = Column(String(100))

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    company = Column(String(200))
    location = Column(String(100))
    experience_level = Column(String(50))
    skills_required = Column(Text)
    description = Column(Text)

def init_db():
    Base.metadata.drop_all(bind=engine)   # optional: clean start in dev
    Base.metadata.create_all(bind=engine)

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    job_id = Column(Integer)