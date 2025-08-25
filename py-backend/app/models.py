from sqlalchemy import String, Boolean, DateTime, ForeignKey, Integer, UniqueConstraint, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from enum import Enum

from .db import Base

class Role(str, Enum):
    USER = "USER"
    ADMIN = "ADMIN"

# Match Prisma default names (quoted identifiers) to avoid frontend change
class User(Base):
    __tablename__ = "User"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    picture: Mapped[str | None] = mapped_column(String, nullable=True)
    role: Mapped[Role] = mapped_column(SAEnum(Role), default=Role.USER, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    files = relationship("File", back_populates="user", cascade="all, delete-orphan")
    intrusions = relationship("Intrusion", back_populates="user", cascade="all, delete-orphan")

class File(Base):
    __tablename__ = "File"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)
    originalName: Mapped[str] = mapped_column(String, nullable=False)
    storageKey: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    mime: Mapped[str] = mapped_column(String, nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    isHoney: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="files")
    intrusions = relationship("Intrusion", back_populates="file", cascade="all, delete-orphan")

class Intrusion(Base):
    __tablename__ = "Intrusion"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)
    fileId: Mapped[str] = mapped_column(String, ForeignKey("File.id", ondelete="CASCADE"), nullable=False)
    ip: Mapped[str | None] = mapped_column(String, nullable=True)
    userAgent: Mapped[str | None] = mapped_column(String, nullable=True)
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="intrusions")
    file = relationship("File", back_populates="intrusions")
