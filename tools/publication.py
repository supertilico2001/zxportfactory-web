"""Publication times shared by the magazine generator and archive checks."""
from datetime import date, datetime, timezone
from functools import lru_cache
import re
from zoneinfo import ZoneInfo

MADRID = ZoneInfo('Europe/Madrid')
TIMESTAMP = re.compile(
    r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})'
)


@lru_cache(maxsize=None)
def parse_publication(value):
    """Return a date for legacy records or an aware datetime for new ones."""
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        return date.fromisoformat(value)
    if TIMESTAMP.fullmatch(value):
        return datetime.fromisoformat(value.replace('Z', '+00:00'))
    raise ValueError(f'Invalid published_at: {value!r}. Use YYYY-MM-DD or ISO 8601 with a time zone.')


def publication(story):
    return parse_publication(story.get('published_at') or story['date'])


def local_publication(story):
    value = publication(story)
    return value.astimezone(MADRID) if isinstance(value, datetime) else value


def publication_day(story):
    value = local_publication(story)
    return (value.date() if isinstance(value, datetime) else value).isoformat()


def publication_key(story, position):
    value = publication(story)
    instant = value.astimezone(timezone.utc) if isinstance(value, datetime) else None
    # Within a local day, precise times sort first. Legacy items retain insertion order.
    return publication_day(story), instant is not None, instant, position
