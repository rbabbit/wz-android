"""Read the public projection of completed game reports."""

from contextlib import closing
import json
import re
import sqlite3
from urllib.parse import parse_qs

from wz2100_match_reports import COMBAT_KEYS
from wz2100_schema3 import public_capture, PUBLIC_RECORDS_SQL


PUBLIC_ID = re.compile(r"[0-9a-f]{32}")
PAGE_FIELDS = ("id", "mode", "map", "difficulty", "reportedAt", "result", "seconds", "engineSeconds", "resumed")
PAGE_COLUMNS = "public_id, mode, map, difficulty, ended_at, result, seconds, engine_seconds, resumed"
PUBLIC_PARTICIPANT_FIELDS = {"slot", "side", "researchCount", "researchTotal", *COMBAT_KEYS}


class InvalidBattleQuery(ValueError):
    """A battle link or list filter could not be parsed."""


def query_parameters(query):
    try:
        values = parse_qs(query, keep_blank_values=True, max_num_fields=4)
    except ValueError as error:
        raise InvalidBattleQuery from error
    if any(len(entries) != 1 for entries in values.values()):
        raise InvalidBattleQuery
    return {key: entries[0] for key, entries in values.items()}


def public_summary(row):
    item = dict(zip(PAGE_FIELDS, row))
    item["resumed"] = bool(item["resumed"])
    item["kind"] = "multiplayer-report" if item["mode"] == "multiplayer" else "match"
    return item


def list_battles(database_path, query, modes):
    params = query_parameters(query)
    page_size = params.get("limit", "12")
    mode = params.get("mode", "")
    before = params.get("before", "")
    map_name = params.get("map", "")
    if (not re.fullmatch(r"[0-9]{1,2}", page_size) or not 1 <= int(page_size) <= 30
            or (mode and mode not in modes) or (before and not PUBLIC_ID.fullmatch(before))
            or len(map_name) > 160 or set(params) - {"limit", "mode", "before", "map"}):
        raise InvalidBattleQuery

    limit = int(page_size)
    conditions = ["public_id IS NOT NULL"]
    values = []
    if mode:
        conditions.append("mode = ?")
        values.append(mode)
    if map_name:
        conditions.append("map = ?")
        values.append(map_name)
    with closing(sqlite3.connect(f"file:{database_path}?mode=ro", uri=True, timeout=2)) as database:
        if before:
            cursor = database.execute(f"SELECT ended_at FROM ({PUBLIC_RECORDS_SQL}) WHERE public_id IS NOT NULL AND public_id = ?",
                                      (before,)).fetchone()
            if cursor is None:
                raise InvalidBattleQuery
            conditions.append("(ended_at, public_id) < (?, ?)")
            values.extend((cursor[0], before))
        rows = database.execute(f"""SELECT {PAGE_COLUMNS} FROM ({PUBLIC_RECORDS_SQL})
            WHERE {' AND '.join(conditions)} ORDER BY ended_at DESC, public_id DESC LIMIT ?""",
                                (*values, limit + 1)).fetchall()
    return {"battles": [public_summary(row) for row in rows[:limit]],
            "nextCursor": rows[limit - 1][0] if len(rows) > limit else None}


def battle_details(database_path, query, research_catalogue):
    params = query_parameters(query)
    if params.keys() != {"id"} or not PUBLIC_ID.fullmatch(params["id"]):
        raise InvalidBattleQuery
    with closing(sqlite3.connect(f"file:{database_path}?mode=ro", uri=True, timeout=2)) as database:
        row = database.execute(f"""SELECT {PAGE_COLUMNS}, participants, capture_metadata_json FROM ({PUBLIC_RECORDS_SQL})
            WHERE public_id IS NOT NULL AND public_id = ?""", (params["id"],)).fetchone()
    if row is None:
        return None

    item = public_summary(row[:-2])
    known_topics = research_catalogue.get("campaign" if item["mode"] == "campaign" else "skirmish", {})
    labels = {}
    participants = []
    for recorded in json.loads(row[-2]):
        participant, supplied_labels = public_capture(recorded, known_topics)
        labels.update(supplied_labels)
        participants.append(participant)
    metadata = json.loads(row[-1] or "{}")
    for key in ("captureStatus", "captureSource", "researchProvenance"):
        if key in metadata:
            item[key] = metadata[key]
    return {"battle": dict(item, participants=participants), "researchLabels": labels}
