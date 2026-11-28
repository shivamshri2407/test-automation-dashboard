from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "User"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class TestSuite(Base):
    __tablename__ = "test_suite"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    test_runs = relationship(
        "TestRun",
        back_populates="test_suite",
        cascade="all, delete-orphan"
    )


class TestRun(Base):
    __tablename__ = "test_runs"

    id = Column(Integer, primary_key=True, index=True)

    test_suite_id = Column(
        Integer,
        ForeignKey("test_suite.id"),
        nullable=False
    )

    triggered_by = Column(String, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, nullable=False)
    git_commit_sha = Column(String, nullable=True)

    test_suite = relationship(
        "TestSuite",
        back_populates="test_runs"
    )

    test_cases = relationship(
        "TestCase",
        back_populates="test_run",
        cascade="all, delete-orphan"
    )


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)

    test_run_id = Column(
        Integer,
        ForeignKey("test_runs.id"),
        nullable=False
    )

    name = Column(String, nullable=False)
    status = Column(String, nullable=False)
    duration_ms = Column(Integer, nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    test_run = relationship(
        "TestRun",
        back_populates="test_cases"
    )