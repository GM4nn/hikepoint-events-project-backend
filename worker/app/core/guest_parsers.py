import uuid
from typing import Any
from decimal import Decimal, InvalidOperation


class GuestConverter:
    VALID_RSVP: set[str] = {"PENDING", "CONFIRMED", "DECLINED"}
    TRUTHY: set[str] = {"true", "1", "yes", "si", "sí", "t"}

    def convert(self, row: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        guest_name: str | None = self._to_str(row.get("guest_name"))
        if not guest_name:
            return None, "Falta el nombre del invitado"

        party_size, size_error = self._parse_party_size(row.get("party_size"))
        if size_error:
            return None, size_error

        code: str | None = self._to_str(row.get("code"))
        if not code:
            return None, "Falta el código del invitado"

        raw_event_id: str | None = self._to_str(row.get("event_id"))
        if not raw_event_id:
            return None, "Falta el event_id"

        try:
            event_uuid: uuid.UUID = uuid.UUID(raw_event_id)
        except ValueError:
            return None, "event_id no tiene un formato UUID válido"

        rsvp: str = (self._to_str(row.get("rsvp_status")) or "PENDING").upper()
        if rsvp not in self.VALID_RSVP:
            rsvp = "PENDING"

        sale_price, price_error = self._parse_sale_price(row.get("sale_price"))
        if price_error:
            return None, price_error

        return {
            "id": uuid.uuid4(),
            "guest_name": guest_name,
            "label": self._to_str(row.get("label")),
            "is_graduate": self._to_bool(row.get("is_graduate")),
            "party_size": party_size,
            "code": code,
            "rsvp_status": rsvp,
            "event_id": event_uuid,
            "ticket_status": (self._to_str(row.get("ticket_status")) or "PENDING").upper(),
            "sale_price": sale_price,
        }, None

    def _parse_party_size(self, value: Any) -> tuple[int, str | None]:
        if value is None or str(value).strip() == "":
            return 1, None
        try:
            parsed: float = float(str(value).strip())
            if not parsed.is_integer():
                return 0, "party_size debe ser un número entero"
            party_size: int = int(parsed)
        except ValueError:
            return 0, "party_size debe ser un número entero"

        if party_size < 1:
            return 0, "party_size debe ser 1 o mayor"
        return party_size, None

    def _to_bool(self, value: Any) -> bool:
        if isinstance(value, bool):
            return value
        if value is None:
            return False
        return str(value).strip().lower() in self.TRUTHY

    def _to_str(self, value: Any) -> str | None:
        if value is None:
            return None
        text: str = str(value).strip()
        return text if text and text.lower() != "nan" else None

    def _parse_sale_price(self, value: Any) -> tuple[Decimal | None, str | None]:
        text: str | None = self._to_str(value)
        if text is None:
            return None, None

        error = "sale_price debe ser un número de 0 o más"
        
        try:
            price = Decimal(text)
        
        except InvalidOperation:
            return None, error

        if not price.is_finite() or price < 0:
            return None, error
        
        return price, None