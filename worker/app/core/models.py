import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Event(Base):
    __tablename__ = "event"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    event_code: Mapped[str]


class Guest(Base):
    __tablename__ = "guest"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID]
    guest_name: Mapped[str]
    label: Mapped[str | None]
    is_graduate: Mapped[bool | None] = mapped_column(Boolean, default=False)
    party_size: Mapped[int]
    code: Mapped[str]
    rsvp_status: Mapped[str] = mapped_column(String, default="PENDING")
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
