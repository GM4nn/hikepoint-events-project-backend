import io
import json
import time
from celery import group, shared_task
from celery.result import GroupResult
from celery.utils.log import get_task_logger
from core. constants import BATCH
from services.s3_storage import S3Storage
from repositories.guests import GuestRepository
from services.database import get_database
from core.utils import generate_code, parse_csv_bytes
from core.guest_parsers import GuestConverter
from services.app_redis import redis_client

import pandas as pd

logger = get_task_logger(__name__)


@shared_task(name="guests.processing_file", bind=True)
def processing_file(self, key, event_code):
    
    logger.info("[MAIN TASK]. key=%s event_code=%s", key, event_code)

    session = get_database().session()
    guest_repository = GuestRepository(session)

    try:
        event_id: str = guest_repository.find_event_id(event_code)
    except Exception as e:
        logger.error(f"Has a error in get event from code {e}")
    finally:
        session.close()

    if event_id is None:
        logger.error(f"The event not found {event_code}")
        return

    logger.info("[EVENT] Event founded: %s", event_id)

    s3_storage: S3Storage = S3Storage()
    
    raw_bytes: bytes = s3_storage.download(key)
    logger.info("[FILE] Download successfull %s bytes", len(raw_bytes))
    
    rows: list[dict[str, str]] = parse_csv_bytes(raw_bytes)
    
    rows: list[dict[str, str]] = parse_csv_bytes(raw_bytes)
    
    for idx, r in enumerate(rows, start=2):
        r["_row"] = idx

    df = pd.read_csv(io.BytesIO(raw_bytes), encoding="utf-8-sig")
    logger.info("[FILE] PREVIEW:\n%s", df.head().to_string())

    batchs = [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]
    ids = [f"{self.request.id}:{n}" for n in range(len(batchs))]

    childs = [self.app.AsyncResult(i) for i in ids]
    GroupResult(self.request.id, childs, app=self.app).save()

    logger.info(
        "[FILE] PROCESSING %s BATCHES (%s ROWS, MAX %s PER BATCH)",
        len(batchs), len(rows), BATCH,
    )

    group(
        processing_batch.s(batch, event_id, self.request.id, len(batchs)).set(task_id=task_id)
        for batch, task_id in zip(batchs, ids)
    ).apply_async()

    return {"total_guests": len(rows), "subtareas": ids}


@shared_task(name="guests.processing_batch")
def processing_batch(rows: list[dict], event_id: str, task_id: str, total_batches: int):
    logger.info("[BATCH] PROCESSING BATCH... FROM EVENT %s", event_id)

    channel = f"sse_task_{task_id}"

    time.sleep(10)

    converter = GuestConverter()
    errors = []
    valid = []

    for row in rows:
        row.setdefault("event_id", event_id)
        clean_row, reason = converter.convert(row)

        if reason:
            errors.append(
                {
                    "row": row["_row"],
                    "name": row.get("guest_name") or "",
                    "reason": reason,
                }
            )
        else:
            clean_row["_row"] = row["_row"]
            valid.append(clean_row)

    not_guest_fields = {"_row", "ticket_status", "sale_price"}
    db_payload = [
        {k: v for k, v in item.items() if k not in not_guest_fields}
        for item in valid
    ]

    inserted = set()
    created_tickets = 0
    failed = False
    session = get_database().session()

    try:
        repository = GuestRepository(session)
        inserted = repository.bulk_insert(db_payload)

        #  One ticket for each guests if inserted
        created_tickets = repository.bulk_insert_tickets([
            {
                "guest_id": item["id"],
                "number_of_seats": item["party_size"],
                "ticket_code": generate_code(),
                "ticket_status": item["ticket_status"],
                "sale_price": item["sale_price"],
            }
            for item in valid
            if item["id"] in inserted
        ])
        session.commit()

    except Exception as e:
        session.rollback()
        inserted, created_tickets, failed = set(), 0, True
        logger.exception("Error when save a batch %s", e)
    finally:
        session.close()

    reason = (
        "No se pudo guardar en la base de datos"
        if failed
        else "Nombre o código del invitado duplicado en este evento"
    )

    for row in valid:
        if row["id"] not in inserted:
            errors.append(
                {"row": row["_row"], "name": row["guest_name"], "reason": reason}
            )

    subscribers = redis_client.publish(channel, json.dumps({
        "event": "batch_processed",
        "data": json.dumps({
            "job_id": task_id,
            "total_batches": total_batches,
            "processed_rows": len(rows),
            "created_rows": len(inserted),
            "created_tickets": created_tickets,
            "errors": errors,
        }),
    }))
    logger.info("[BATCH] SSE publish channel=%s subscribers=%s", channel, subscribers)

    return {
        "processed": len(rows),
        "rows_errors": errors,
        "created": len(inserted),
        "created_tickets": created_tickets,
    }