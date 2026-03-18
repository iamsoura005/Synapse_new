from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey,
    Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship, DeclarativeBase
import enum


class Base(DeclarativeBase):
    pass


# ── Enums ────────────────────────────────────────────────────────────────────

class NegotiationStatus(str, enum.Enum):
    IDLE = "idle"
    SIMULATING = "simulating"
    NEGOTIATING = "negotiating"
    AGREED = "agreed"
    FAILED = "failed"


# ── Models ───────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    telegram_id = Column(String(64), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    agent = relationship("Agent", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    personality_json = Column(JSON, nullable=False, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="agent")
    negotiations_as_a = relationship(
        "Negotiation", foreign_keys="Negotiation.agent_a_id", back_populates="agent_a"
    )
    negotiations_as_b = relationship(
        "Negotiation", foreign_keys="Negotiation.agent_b_id", back_populates="agent_b"
    )
    rounds = relationship("NegotiationRound", back_populates="agent")
    memory_logs = relationship("MemoryLog", back_populates="agent", cascade="all, delete-orphan")


class Negotiation(Base):
    __tablename__ = "negotiations"

    id = Column(Integer, primary_key=True, index=True)
    agent_a_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    agent_b_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    intent = Column(Text, nullable=True)
    status = Column(SAEnum(NegotiationStatus), default=NegotiationStatus.IDLE, nullable=False)
    result_json = Column(JSON, nullable=True)
    proof_hash = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    agent_a = relationship("Agent", foreign_keys=[agent_a_id], back_populates="negotiations_as_a")
    agent_b = relationship("Agent", foreign_keys=[agent_b_id], back_populates="negotiations_as_b")
    rounds = relationship("NegotiationRound", back_populates="negotiation", cascade="all, delete-orphan")


class NegotiationRound(Base):
    __tablename__ = "negotiation_rounds"

    id = Column(Integer, primary_key=True, index=True)
    negotiation_id = Column(Integer, ForeignKey("negotiations.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    offer_json = Column(JSON, nullable=False)
    round_no = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    negotiation = relationship("Negotiation", back_populates="rounds")
    agent = relationship("Agent", back_populates="rounds")


class MemoryLog(Base):
    __tablename__ = "memory_logs"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    summary = Column(Text, nullable=False)
    context_tags = Column(JSON, nullable=True)  # e.g. ["food", "budget_flexible"]
    created_at = Column(DateTime, default=datetime.utcnow)

    agent = relationship("Agent", back_populates="memory_logs")
