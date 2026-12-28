"""Daily study activity for the /progress heatmap.

The numbers come from rows the app already writes; nothing is invented and no
new table is needed:

- lessons completed  -> ``lesson_progress.completed_at`` (where is_completed)
- practice answered  -> ``submissions.submitted_at`` (one row per answer)
- quiz attempts      -> ``quiz_attempts.completed_at`` (submitted or expired)
- minutes studied    -> recorded seconds on that day: quiz
                        ``duration_seconds`` plus ``lesson_progress.time_spent_seconds``
                        of the lessons last updated that day, rounded to the nearest minute.
                        Lesson time is stored once per lesson, so a lesson read
                        over several days counts on the day of its last update.
                        This is an estimate and the UI says so.

Days are bucketed in the learner's local time. The browser sends its offset
from UTC in minutes (east positive, e.g. India = +330); the server has no
timezone column, so the offset is a request parameter with a safe range.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from typing import Iterable, Optional

DEFAULT_WEEKS = 12
MAX_WEEKS = 26
MIN_TZ_OFFSET_MINUTES = -720
MAX_TZ_OFFSET_MINUTES = 840

# Level thresholds on the number of items done that day
# (lessons completed + practice answers + quiz attempts).
LEVEL_THRESHOLDS = ((1, 1), (3, 2), (6, 3), (10, 4))


def clamp_offset(tz_offset_minutes: int) -> int:
    return max(MIN_TZ_OFFSET_MINUTES, min(MAX_TZ_OFFSET_MINUTES, int(tz_offset_minutes)))


def local_date(moment: datetime, tz_offset_minutes: int) -> date:
    """Calendar date of a UTC timestamp in a fixed-offset local timezone."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    shifted = moment.astimezone(timezone.utc) + timedelta(minutes=clamp_offset(tz_offset_minutes))
    return shifted.date()


def window_for(today_local: date, weeks: int) -> tuple[date, date]:
    """First and last day of the grid: whole Monday-to-Sunday weeks.

    The last column is the week that contains ``today_local``; the grid grows
    to the left, so every column is a complete week and future days of the
    current week are flagged instead of dropped.
    """
    current_monday = today_local - timedelta(days=today_local.weekday())
    start = current_monday - timedelta(weeks=weeks - 1)
    end = current_monday + timedelta(days=6)
    return start, end


def utc_window(start_day: date, end_day: date, tz_offset_minutes: int) -> tuple[datetime, datetime]:
    """UTC bounds that cover local days ``start_day`` .. ``end_day`` (inclusive)."""
    offset = timedelta(minutes=clamp_offset(tz_offset_minutes))
    start = datetime.combine(start_day, time.min, tzinfo=timezone.utc) - offset
    end = datetime.combine(end_day + timedelta(days=1), time.min, tzinfo=timezone.utc) - offset
    return start, end


def heat_level(items: int) -> int:
    """Intensity 0-4 from the number of items done that day."""
    level = 0
    for minimum, value in LEVEL_THRESHOLDS:
        if items >= minimum:
            level = value
    return level


@dataclass
class _Bucket:
    lessons_completed: int = 0
    practice_answered: int = 0
    quiz_attempts: int = 0
    seconds: int = 0


@dataclass
class ActivityDay:
    date: date
    lessons_completed: int = 0
    practice_answered: int = 0
    quiz_attempts: int = 0
    minutes_studied: int = 0
    level: int = 0
    is_today: bool = False
    is_future: bool = False

    @property
    def items(self) -> int:
        return self.lessons_completed + self.practice_answered + self.quiz_attempts


@dataclass
class Activity:
    weeks: int
    start: date
    end: date
    today: date
    tz_offset_minutes: int
    days: list[ActivityDay] = field(default_factory=list)


def build_activity(
    *,
    now: datetime,
    weeks: int = DEFAULT_WEEKS,
    tz_offset_minutes: int = 0,
    lesson_completions: Iterable[datetime] = (),
    lesson_time: Iterable[tuple[Optional[datetime], Optional[int]]] = (),
    practice_answers: Iterable[datetime] = (),
    quiz_attempts: Iterable[tuple[Optional[datetime], Optional[int]]] = (),
) -> Activity:
    """Bucket raw timestamps into one entry per day of the 12-week grid."""
    weeks = max(1, min(MAX_WEEKS, int(weeks)))
    offset = clamp_offset(tz_offset_minutes)
    today_local = local_date(now, offset)
    start, end = window_for(today_local, weeks)
    total_days = (end - start).days + 1
    buckets = {start + timedelta(days=i): _Bucket() for i in range(total_days)}

    def bucket_for(moment: Optional[datetime]) -> Optional[_Bucket]:
        if moment is None:
            return None
        return buckets.get(local_date(moment, offset))

    for moment in lesson_completions:
        bucket = bucket_for(moment)
        if bucket is not None:
            bucket.lessons_completed += 1

    for moment, seconds in lesson_time:
        bucket = bucket_for(moment)
        if bucket is not None and seconds and seconds > 0:
            bucket.seconds += int(seconds)

    for moment in practice_answers:
        bucket = bucket_for(moment)
        if bucket is not None:
            bucket.practice_answered += 1

    for moment, seconds in quiz_attempts:
        bucket = bucket_for(moment)
        if bucket is not None:
            bucket.quiz_attempts += 1
            if seconds and seconds > 0:
                bucket.seconds += int(seconds)

    days: list[ActivityDay] = []
    for day in sorted(buckets):
        bucket = buckets[day]
        items = bucket.lessons_completed + bucket.practice_answered + bucket.quiz_attempts
        days.append(
            ActivityDay(
                date=day,
                lessons_completed=bucket.lessons_completed,
                practice_answered=bucket.practice_answered,
                quiz_attempts=bucket.quiz_attempts,
                minutes_studied=int(bucket.seconds / 60 + 0.5) if bucket.seconds > 0 else 0,
                level=heat_level(items),
                is_today=day == today_local,
                is_future=day > today_local,
            )
        )

    return Activity(
        weeks=weeks,
        start=start,
        end=end,
        today=today_local,
        tz_offset_minutes=offset,
        days=days,
    )
