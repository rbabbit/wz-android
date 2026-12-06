"""Validate and store anonymous, retry-safe match reports."""

from datetime import datetime, timezone
import json
import re
from secrets import token_hex
from uuid import UUID

MAX_MATCH_BYTES = 128 * 1024
COMPLETED_RESULTS = ("win", "loss", "draw", "finished")
RESULTS = (*COMPLETED_RESULTS, "left")
FALLBACK_MAPS = {"unknown": "Unknown map", "custom": "Custom map"}
RESEARCH_ID = re.compile(r"R-[A-Za-z0-9_.-]{1,95}")
APP_VERSION = re.compile(r"[0-9]{1,5}(?:\.[0-9]{1,5}){2,3}")
MAP_HASH = re.compile(r"[0-9a-f]{64}")
COMBAT_KEYS = {"unitKills", "unitsLost", "structuresDestroyed", "structuresLost", "unitsBuilt", "structuresBuilt"}
RESEARCH_KEYS = {"researchCount", "researchCompleted", "researchTotal"}
COUNTERS = (*COMBAT_KEYS, "researchCount")
MAX_SECONDS = 604800


class MatchConflict(ValueError):
    """A session identifier has incompatible match data."""


def create_table(database):
    database.execute("""CREATE TABLE IF NOT EXISTS match_reports (
        session_id TEXT PRIMARY KEY,
        mode TEXT NOT NULL,
        map TEXT NOT NULL,
        map_hash TEXT,
        difficulty TEXT NOT NULL,
        app_version TEXT,
        distribution TEXT,
        resumed INTEGER NOT NULL,
        started_at TEXT,
        ended_at TEXT,
        ended_day TEXT,
        result TEXT,
        seconds INTEGER,
        engine_seconds INTEGER,
        participants TEXT,
        has_combat INTEGER,
        has_research INTEGER,
        local_unit_kills INTEGER,
        bot_unit_kills INTEGER,
        public_id TEXT
    ) WITHOUT ROWID""")
    if not any(column[1] == "public_id" for column in database.execute("PRAGMA table_info(match_reports)")):
        # Existing reports arrived under the private dashboard policy.
        database.execute("ALTER TABLE match_reports ADD COLUMN public_id TEXT")
    database.execute("""CREATE UNIQUE INDEX IF NOT EXISTS match_reports_public_id
        ON match_reports (public_id) WHERE public_id IS NOT NULL""")
    database.execute("""CREATE INDEX IF NOT EXISTS match_reports_public_recent
        ON match_reports (ended_at DESC, public_id DESC) WHERE public_id IS NOT NULL""")
    database.execute("""CREATE INDEX IF NOT EXISTS match_reports_public_mode
        ON match_reports (mode, ended_at DESC, public_id DESC) WHERE public_id IS NOT NULL""")
    database.execute("""CREATE INDEX IF NOT EXISTS match_reports_daily
        ON match_reports (ended_day, mode, map, difficulty, result, has_combat, has_research,
                          local_unit_kills, bot_unit_kills) WHERE ended_day IS NOT NULL""")
    database.execute("""CREATE INDEX IF NOT EXISTS match_reports_recent
        ON match_reports (ended_day DESC, ended_at DESC, session_id) WHERE ended_day IS NOT NULL""")


def bounded_int(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def parse_participants(items):
    if not isinstance(items, list) or len(items) > 16:
        raise ValueError("invalid participants")
    allowed_keys = {"slot", "side", "researchCompleted", "researchTotal", *COUNTERS}
    slots = set()
    has_local = False
    for item in items:
        if not isinstance(item, dict) or not {"slot", "side"} <= item.keys() <= allowed_keys:
            raise ValueError("invalid participant fields")
        slot, side = item["slot"], item["side"]
        if (not bounded_int(slot, 0, 31) or slot in slots or side not in ("local", "bot", "human")
                or (side == "local" and has_local)):
            raise ValueError("invalid participant slot or side")
        slots.add(slot)
        has_local |= side == "local"
        for key in COUNTERS:
            if key in item and not bounded_int(item[key], 0, 1_000_000):
                raise ValueError("invalid participant count")
        if "researchCompleted" in item:
            topics = item["researchCompleted"]
            if (not isinstance(topics, list) or len(topics) > 1024
                    or not all(isinstance(topic, str) and RESEARCH_ID.fullmatch(topic) for topic in topics)
                    or len(set(topics)) != len(topics)):
                raise ValueError("invalid completed research")
        if "researchTotal" in item:
            observed = max(item.get("researchCount", 0), len(item.get("researchCompleted", ())))
            if not bounded_int(item["researchTotal"], observed, 10000):
                raise ValueError("invalid research total")
    return sorted(items, key=lambda item: item["slot"])


def parse_match(report, known_maps, modes, difficulties):
    required = {"schema", "sessionId", "phase", "mode", "map", "difficulty"}
    optional = {"appVersion", "distribution", "resumed", "mapHash"}
    if not isinstance(report, dict) or not required <= report.keys() or type(report["schema"]) is not int:
        raise ValueError("invalid report")
    if report["schema"] != 2 or report["phase"] not in ("start", "end"):
        raise ValueError("invalid schema or phase")
    session_id, mode, name, difficulty = (report[key] for key in ("sessionId", "mode", "map", "difficulty"))
    if not all(isinstance(value, str) for value in (session_id, mode, name, difficulty)):
        raise ValueError("invalid metadata")
    identifier = UUID(session_id)
    if identifier.version != 4 or str(identifier) != session_id:
        raise ValueError("invalid session identifier")
    if mode not in modes or difficulty not in difficulties:
        raise ValueError("invalid mode or difficulty")
    if name not in known_maps.get(mode, ()) and name not in FALLBACK_MAPS:
        raise ValueError("unknown map label")
    if "mapHash" in report and (not isinstance(report["mapHash"], str) or not MAP_HASH.fullmatch(report["mapHash"])):
        raise ValueError("invalid map hash")
    if "appVersion" in report and (not isinstance(report["appVersion"], str) or not APP_VERSION.fullmatch(report["appVersion"])):
        raise ValueError("invalid app version")
    if "distribution" in report and report["distribution"] not in ("direct", "play", "unknown"):
        raise ValueError("invalid distribution")
    if "resumed" in report and type(report["resumed"]) is not bool:
        raise ValueError("invalid resume flag")
    parsed = {**report, "map": FALLBACK_MAPS.get(name, name)}
    if report["phase"] == "start":
        if not report.keys() <= required | optional:
            raise ValueError("unexpected start fields")
        return parsed
    required |= {"result", "seconds"}
    if (not required <= report.keys() <= required | optional | {"participants", "engineSeconds"}
            or report["result"] not in RESULTS or not bounded_int(report["seconds"], 0, MAX_SECONDS)
            or ("engineSeconds" in report and not bounded_int(report["engineSeconds"], 0, MAX_SECONDS))):
        raise ValueError("invalid end fields")
    parsed["participants"] = parse_participants(report.get("participants", []))
    return parsed


def reported_kills(participants, side):
    kills = [participant["unitKills"] for participant in participants
             if participant["side"] == side and "unitKills" in participant]
    return sum(kills) if kills else None


def increment_starts(database, day, mode):
    database.execute("""INSERT INTO mode_totals (day, mode, starts) VALUES (?, ?, 1)
        ON CONFLICT (day, mode) DO UPDATE SET starts = starts + 1""", (day, mode))


def increment_sessions(database, day, mode, map_name, difficulty, result, seconds):
    database.execute("""INSERT INTO mode_sessions (day, mode, map, difficulty, result, sessions, seconds)
        VALUES (?, ?, ?, ?, ?, 1, ?) ON CONFLICT (day, mode, map, difficulty, result)
        DO UPDATE SET sessions = sessions + 1, seconds = seconds + excluded.seconds""",
        (day, mode, map_name, difficulty, result, seconds))


def merge_metadata(previous, incoming, *unknown_values):
    if incoming in (previous, None, *unknown_values):
        return previous
    if previous in (None, *unknown_values):
        return incoming
    raise MatchConflict("session metadata changed")


def store_match(database, report):
    now = datetime.now(timezone.utc)
    day = now.date().isoformat()
    timestamp = now.isoformat(timespec="seconds").replace("+00:00", "Z")
    identifier, mode, name, difficulty = (report[key] for key in ("sessionId", "mode", "map", "difficulty"))
    app_version, distribution = report.get("appVersion"), report.get("distribution")
    map_hash = report.get("mapHash")
    resumed = report.get("resumed", False)
    is_start = report["phase"] == "start"
    database.execute("BEGIN IMMEDIATE")
    existing = database.execute("""SELECT mode, map, map_hash, difficulty, app_version, distribution, resumed,
            result, seconds, engine_seconds, participants
        FROM match_reports WHERE session_id = ?""", (identifier,)).fetchone()
    if existing is None:
        database.execute("""INSERT INTO match_reports
            (session_id, mode, map, map_hash, difficulty, app_version, distribution, resumed, started_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (identifier, mode, name, map_hash, difficulty, app_version, distribution, resumed,
             timestamp if is_start else None))
        if not resumed:
            increment_starts(database, day, mode)
    else:
        (previous_mode, previous_name, previous_hash, previous_difficulty, previous_version,
         previous_distribution, previous_resumed, *previous_result) = existing
        if previous_mode != mode or previous_resumed != resumed:
            raise MatchConflict("session mode or resume flag changed")
        unknown_names = (FALLBACK_MAPS["unknown"], "Online map") if mode == "multiplayer" else (FALLBACK_MAPS["unknown"],)
        name = merge_metadata(previous_name, name, *unknown_names)
        map_hash = merge_metadata(previous_hash, map_hash)
        difficulty = merge_metadata(previous_difficulty, difficulty, "unknown")
        app_version = merge_metadata(previous_version, app_version)
        distribution = merge_metadata(previous_distribution, distribution, "unknown")
    if is_start:
        return
    participants = report["participants"]
    result, seconds, engine_seconds = report["result"], report["seconds"], report.get("engineSeconds")
    details = json.dumps(participants, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    if existing is not None and previous_result[0] is not None:
        if previous_result != [result, seconds, engine_seconds, details]:
            raise MatchConflict("session result already recorded")
        return
    public_id = token_hex(16) if result in COMPLETED_RESULTS else None
    database.execute("""UPDATE match_reports SET map = ?, map_hash = ?, difficulty = ?, app_version = ?, distribution = ?,
        ended_at = ?, ended_day = ?,
        result = ?, seconds = ?, engine_seconds = ?, participants = ?, has_combat = ?, has_research = ?,
        local_unit_kills = ?, bot_unit_kills = ?, public_id = ?
        WHERE session_id = ?""",
        (name, map_hash, difficulty, app_version, distribution, timestamp, day, result, seconds, engine_seconds, details,
         any(COMBAT_KEYS & participant.keys() for participant in participants),
         any(RESEARCH_KEYS & participant.keys() for participant in participants),
         reported_kills(participants, "local"), reported_kills(participants, "bot"), public_id, identifier))
    increment_sessions(database, day, mode, name, difficulty, "left" if result == "left" else "finished", seconds)
