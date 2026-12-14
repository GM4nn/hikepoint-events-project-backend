from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from core.models import Event, Guest, GuestTicket
import uuid


class GuestRepository:

    def __init__(self, session: Session):
        self.session = session

    def find_event_id(self, event_code: str) -> str | None:
        
        query = select(Event.id).where(Event.event_code == event_code)
        event_id = self.session.scalar(query)

        return str(event_id) if event_id else None

    def bulk_insert(self, values: list[dict]) -> set:
        
        if not values:
            return set()

        query = (
            insert(Guest)
            .values([{**value, "updated_at": func.now()} for value in values])
            .on_conflict_do_nothing()
            .returning(Guest.id)
        )
        return set(self.session.scalars(query).all())

    def bulk_insert_tickets(self, values: list[dict]) -> int:

        if not values:
            return 0

        query = insert(GuestTicket).values(
            [{**value, "ticket_id": uuid.uuid4(), "updated_at": func.now()} for value in values]
        )
        self.session.execute(query)
        return len(values)