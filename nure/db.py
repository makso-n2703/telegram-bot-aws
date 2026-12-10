
import boto3
import json
import os

from botocore.exceptions import ClientError
from nure.event import Event

s3 = boto3.client("s3", region_name="eu-north-1")
BUCKET = os.environ["SCHEDULES_BUCKET"]


def delete_schedule(schedule_id: str) -> None:
    s3.delete_object(
        Bucket=BUCKET,
        Key=f"schedules/{schedule_id}.json"
    )


def create_schedule(schedule_id: str) -> None:
    # S3 не требует создания домена или папки.
    pass


def split_list(lst, chunk_size):
    return [
        lst[i : i + chunk_size]
        for i in range(0, len(lst), chunk_size)
    ]


def put_schedule(schedule_id: str, events: list[Event]) -> None:
    data = [
        {
            "title": event.title,
            "start_date": event.start_date,
            "start_time": event.start_time,
            "end_date": event.end_date,
            "end_time": event.end_time,
        }
        for event in events
    ]

    s3.put_object(
        Bucket=BUCKET,
        Key=f"schedules/{schedule_id}.json",
        Body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json"
    )


def select(schedule_id: str, start_date: str) -> list[Event]:
    try:
        response = s3.get_object(
            Bucket=BUCKET,
            Key=f"schedules/{schedule_id}.json"
        )
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "")
        if error_code in ("NoSuchKey", "404", "NotFound"):
            return []
        raise

    data = json.loads(response["Body"].read().decode("utf-8"))

    events = [
        Event(**item)
        for item in data
        if item["start_date"] == start_date
    ]

    return sorted(events, key=lambda e: e.start_time)
