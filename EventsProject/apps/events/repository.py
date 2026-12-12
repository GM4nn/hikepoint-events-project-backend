from .models import Event


class EventRepository:

    def find_by_code(self, event_code: str) -> Event | None:
        return Event.objects.filter(event_code=event_code).first()