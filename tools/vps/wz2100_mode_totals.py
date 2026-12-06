"""Aggregate game starts and play time by UTC day. --report prints start totals."""

import argparse
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs

from wz2100_match_reports import (MAX_MATCH_BYTES, MatchConflict, create_table, increment_sessions,
                                  increment_starts, parse_match, store_match)
from wz2100_public_battles import InvalidBattleQuery, battle_details, list_battles
from wz2100_schema3 import create_tables as create_v3_tables, ingest as ingest_v3, Rejected as V3Rejected, METRICS_SQL, PRIVATE_RECORDS_SQL
from wz2100_schema3 import private_health

DATABASE = "/var/lib/wz2100-mode-totals/counts.sqlite3"
PATH = "/api/game-mode-count"
MODE_LABELS = {
    "campaign": "Campaign",
    "quick-towers": "Tower Rush",
    "ffa": "Single Player",
    "towers": "Tower Defence",
    "maze-escort": "Tower Run",
    "challenge": "Challenge",
    "maps": "Maps",
    "survival": "Survival",
    "crystal-skirmish": "Crystal Skirmish",
    "duel": "1v1 Duel",
    "multiplayer": "Multiplayer",
}
MODES = tuple(MODE_LABELS)
PAYLOADS = {mode.encode("ascii"): mode for mode in MODES}
MAX_START_BYTES = max(map(len, PAYLOADS))
MAX_SUMMARY_BYTES = 1024
MAX_RECENT_DETAIL_BYTES = 1024 * 1024
STATS_STYLES = Path(__file__).with_name("wz2100_stats.css")
STATS_MAPS = Path(__file__).with_name("wz2100_stats_maps.json")
DASHBOARD_SCRIPT = Path(__file__).with_name("wz2100_dashboard.js")
PLAYERS_PAGE = Path(__file__).with_name("wz2100_players.html")
PLAYERS_STYLES = Path(__file__).with_name("wz2100_players.css")
PLAYERS_SCRIPT = Path(__file__).with_name("wz2100_players.js")
PUBLIC_RESEARCH = Path(__file__).with_name("wz2100_public_research.json")
STATS_PAGE = Path(__file__).with_name("wz2100_stats.html")
DIFFICULTIES = {
    "easy": "Easy", "medium": "Medium", "hard": "Hard", "insane": "Insane",
    "online": "Online", "unknown": "Unknown",
}


def day():
    return datetime.now(timezone.utc).date().isoformat()


def initialise_database():
    with closing(sqlite3.connect(DATABASE)) as database, database:
        database.execute("""CREATE TABLE IF NOT EXISTS mode_totals (
            day TEXT NOT NULL,
            mode TEXT NOT NULL,
            starts INTEGER NOT NULL,
            PRIMARY KEY (day, mode)
        ) WITHOUT ROWID""")
        database.execute("""CREATE TABLE IF NOT EXISTS mode_sessions (
            day TEXT NOT NULL,
            mode TEXT NOT NULL,
            map TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            result TEXT NOT NULL,
            sessions INTEGER NOT NULL,
            seconds INTEGER NOT NULL,
            PRIMARY KEY (day, mode, map, difficulty, result)
        ) WITHOUT ROWID""")
        create_table(database)
        create_v3_tables(database)


def parse_summary(summary, known_maps):
    if not isinstance(summary, dict) or set(summary) != {"mode", "map", "difficulty", "result", "seconds"}:
        return None
    mode, map_name, difficulty, result, seconds = (summary[key] for key in
                                                   ("mode", "map", "difficulty", "result", "seconds"))
    if not all(isinstance(value, str) for value in (mode, map_name, difficulty, result)):
        return None
    if (mode not in MODES or difficulty not in DIFFICULTIES or result not in ("finished", "left")
            or type(seconds) is not int or not 1 <= seconds <= 604800):
        return None
    # Only names from the shipped catalogues may become stored labels.
    if map_name not in known_maps.get(mode, ()):
        return None
    return mode, map_name, difficulty, result, seconds


def report_range(query, default_days):
    today = date.fromisoformat(day())
    try:
        params = parse_qs(query, max_num_fields=6)
    except ValueError:
        params = {}
    requested_date = params.get("date", [today.isoformat()])[0]
    try:
        end = date.fromisoformat(requested_date)
        if end.isoformat() != requested_date or end > today:
            end = today
    except ValueError:
        end = today
    requested_days = params.get("days", [str(default_days)])[0]
    days = int(requested_days) if requested_days in ("1", "7", "30", "90") else default_days
    start = end - timedelta(days=min(days - 1, (end - date.min).days))
    mode = params.get("mode", [""])[0]
    return start, end, mode if mode in MODES else ""


def empty_metrics():
    return {"starts": 0, "sessions": 0, "seconds": 0, "finished": 0, "finishedUnknown": 0,
            "left": 0, "wins": 0, "losses": 0, "draws": 0, "detailed": 0,
            "combatReports": 0, "researchReports": 0,
            "localUnitKills": None, "botUnitKills": None}


def dashboard_data(query, private=False):
    start, end, filter_mode = report_range(query, 30)
    first, last = start.isoformat(), end.isoformat()
    parameters = (first, last, filter_mode) if filter_mode else (first, last)
    criteria = "BETWEEN ? AND ?" + (" AND mode = ?" if filter_mode else "")
    days = {(start + timedelta(days=index)).isoformat(): empty_metrics()
            for index in range((end - start).days + 1)}
    modes = {mode: empty_metrics() for mode in ((filter_mode,) if filter_mode else MODES)}
    maps = {}
    total = empty_metrics()

    def buckets(report_day, mode, map_name, difficulty):
        if mode not in modes:
            return ()
        key = (mode, map_name, difficulty)
        return total, days[report_day], modes[mode], maps.setdefault(key, empty_metrics())

    matches = []
    with closing(sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True, timeout=2)) as database:
        database.execute("BEGIN")
        for report_day, mode, starts in database.execute(f"""SELECT day, mode, starts
                FROM mode_totals WHERE day {criteria}""", parameters):
            if mode in modes:
                for metrics in (total, days[report_day], modes[mode]):
                    metrics["starts"] += starts
        for report_day, mode, map_name, difficulty, result, sessions, seconds in database.execute(f"""
                SELECT day, mode, map, difficulty, result, sessions, seconds
                FROM mode_sessions WHERE day {criteria}""", parameters):
            for metrics in buckets(report_day, mode, map_name, difficulty):
                metrics["sessions"] += sessions
                metrics["seconds"] += seconds
                if result == "left":
                    metrics["left"] += sessions
                else:
                    metrics["finished"] += sessions
                    metrics["finishedUnknown"] += sessions
        for row in database.execute(f"""SELECT ended_day, mode, map, difficulty, result, COUNT(*),
                SUM(has_combat), SUM(has_research), SUM(local_unit_kills), SUM(bot_unit_kills)
                FROM ({METRICS_SQL}) WHERE ended_day {criteria}
                GROUP BY ended_day, mode, map, difficulty, result""", parameters):
            (report_day, mode, map_name, difficulty, result, matches_count, combat_reports, research_reports,
             local_kills, bot_kills) = row
            for metrics in buckets(report_day, mode, map_name, difficulty):
                metrics["detailed"] += matches_count
                metrics["combatReports"] += combat_reports
                metrics["researchReports"] += research_reports
                if result in ("win", "loss", "draw"):
                    metrics[{"win": "wins", "loss": "losses", "draw": "draws"}[result]] += matches_count
                    metrics["finishedUnknown"] -= matches_count
                for key, value in (("localUnitKills", local_kills), ("botUnitKills", bot_kills)):
                    if value is not None:
                        metrics[key] = (metrics[key] or 0) + value
        if private:
            recent_detail_bytes = 0
            fields = ("sessionId", "mode", "map", "mapHash", "difficulty", "appVersion", "distribution", "resumed",
                      "startedAt", "endedAt", "result", "seconds", "engineSeconds", "participants")
            for row in database.execute(f"""SELECT session_id, mode, map, map_hash, difficulty, app_version, distribution, resumed,
                    started_at, ended_at, result, seconds, engine_seconds, participants
                    FROM ({PRIVATE_RECORDS_SQL}) WHERE ended_day {criteria}
                    ORDER BY ended_day DESC, ended_at DESC, session_id LIMIT 50""", parameters):
                match = dict(zip(fields, row))
                recent_detail_bytes += len(match["participants"])
                if recent_detail_bytes > MAX_RECENT_DETAIL_BYTES:
                    break
                match["resumed"] = bool(match["resumed"])
                match["participants"] = json.loads(match["participants"])
                matches.append(match)
    map_rows = [dict(metrics, mode=mode, map=map_name, difficulty=difficulty, starts=None)
                for (mode, map_name, difficulty), metrics in maps.items()]
    map_rows.sort(key=lambda row: (-row["sessions"], -row["seconds"], row["mode"], row["map"], row["difficulty"]))
    data = {"generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"), "from": first, "to": last,
            "totals": total, "days": [dict(metrics, date=name) for name, metrics in days.items()],
            "modes": [dict(metrics, mode=mode, label=MODE_LABELS[mode]) for mode, metrics in modes.items()],
            "maps": map_rows[:200 if private else 75], "mapCount": len(map_rows)}
    if private:
        data["matches"] = matches
    return data


def duration(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h {minutes:02d}m {seconds:02d}s" if hours else f"{minutes}m {seconds:02d}s"


def play_time_rows(groups):
    return "\n".join(
        f'<tr><th scope="row">{MODE_LABELS[mode]}</th><td>{escape(map_name)}</td>'
        f'<td>{DIFFICULTIES[difficulty]}</td><td>{finished:,}</td><td>{left:,}</td>'
        f'<td>{duration(seconds)}</td><td>{duration(seconds // (finished + left))}</td></tr>'
        for mode, map_name, difficulty, finished, left, seconds in groups
    ) or '<tr><td class="empty" colspan="7">No play-time reports for this day.</td></tr>'


def stats_page(query):
    today = day()
    try:
        requested = parse_qs(query, max_num_fields=4).get("date", [today])[0]
        selected = date.fromisoformat(requested).isoformat()
        if selected != requested or selected > today:
            selected = today
    except ValueError:
        selected = today

    totals = dict.fromkeys(MODES, 0)
    with closing(sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True, timeout=2)) as database:
        totals.update(database.execute("SELECT mode, starts FROM mode_totals WHERE day = ?", (selected,)))
        groups = database.execute("""SELECT mode, map, difficulty,
                SUM(CASE WHEN result = 'finished' THEN sessions ELSE 0 END),
                SUM(CASE WHEN result = 'left' THEN sessions ELSE 0 END), SUM(seconds)
            FROM mode_sessions WHERE day = ? GROUP BY mode, map, difficulty
            ORDER BY mode, map COLLATE NOCASE, difficulty""", (selected,)).fetchall()
    maximum = max(1, *(totals[mode] for mode in MODES))
    rows = "\n".join(
        f'<tr><th scope="row">{MODE_LABELS[mode]}</th>'
        f'<td class="mode-meter"><meter min="0" max="{maximum}" value="{totals[mode]}" '
        f'aria-label="{MODE_LABELS[mode]} starts"></meter></td>'
        f'<td class="mode-count">{totals[mode]:,}</td></tr>' for mode in MODES
    )
    starts = sum(totals[mode] for mode in MODES)
    finished_count = sum(group[3] for group in groups)
    left_count = sum(group[4] for group in groups)
    play_seconds = sum(group[5] for group in groups)
    heading_date = date.fromisoformat(selected).strftime("%d %B %Y").lstrip("0")
    today_link = '<a class="today-link" href="/stats">Today</a>' if selected != today else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#121511">
  <title>Game stats · Warzone 2100</title>
  <link rel="stylesheet" href="/stats/style.css?v=2">
</head>
<body>
  <nav class="site-bar" aria-label="Site">
    <div class="page-width"><a href="/">Warzone <span>2100</span></a><span>Android</span></div>
  </nav>
  <main class="page-width">
    <header class="page-header">
      <div>
        <h1>Daily game stats</h1>
        <p><time datetime="{selected}">{heading_date}</time> · UTC</p>
      </div>
      <form class="date-form" action="/stats" method="get">
        <div>
          <label for="date">Report date <span>UTC</span></label>
          <input id="date" name="date" type="date" value="{selected}" max="{today}" required>
        </div>
        <button type="submit">View day</button>
        {today_link}
      </form>
    </header>

    <dl class="summary" aria-label="Daily totals">
      <div><dt>Match starts</dt><dd>{starts:,}</dd></div>
      <div><dt>Play time</dt><dd>{duration(play_seconds)}</dd></div>
      <div><dt>Finished sessions</dt><dd>{finished_count:,}</dd></div>
      <div><dt>Early exits</dt><dd>{left_count:,}</dd></div>
    </dl>

    <section class="report" aria-labelledby="mode-starts">
      <header class="section-header">
        <h2 id="mode-starts">Starts by mode</h2>
        <p>Multiplayer counts each participating app that enters a match.</p>
      </header>
      <table class="starts" aria-labelledby="mode-starts">
        <thead><tr><th scope="col">Game mode</th><th scope="col" class="mode-meter">Relative volume</th>
            <th scope="col" class="mode-count">Starts</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>

    <section class="report" aria-labelledby="play-time">
      <header class="section-header">
        <h2 id="play-time">Play time by map</h2>
        <p>Foreground time reported on {heading_date} UTC.</p>
      </header>
      <div class="table-scroll" tabindex="0" role="region" aria-labelledby="play-time">
        <table class="play-time">
          <thead><tr><th scope="col">Game mode</th><th scope="col">Map</th><th scope="col">Difficulty</th>
            <th scope="col">Finished</th><th scope="col">Left</th>
            <th scope="col">Total time</th><th scope="col">Avg. time</th></tr></thead>
          <tbody>{play_time_rows(groups)}</tbody>
        </table>
      </div>
      <p class="note">Finished sessions recorded a game result. Early exits ended before a result.
        Average time uses all reported sessions in the row.</p>
    </section>
  </main>
</body>
</html>""".encode("utf-8")


class ModeCountHandler(BaseHTTPRequestHandler):
    timeout = 3

    def log_message(self, *_):
        pass

    def do_HEAD(self):
        self.serve_page(send_body=False)

    def do_GET(self):
        self.serve_page(send_body=True)

    def serve_page(self, send_body):
        path, _, query = self.path.partition("?")
        try:
            if path == "/internal/telemetry-health.json" and not query:
                content = json.dumps(private_health(DATABASE), separators=(",", ":")).encode("utf-8")
                content_type = "application/json; charset=utf-8"
            elif path in ("/stats/style.css", "/players/style.css"):
                content = (STATS_STYLES if path.startswith("/stats") else PLAYERS_STYLES).read_bytes()
                content_type = "text/css; charset=utf-8"
            elif path in ("/stats/app.js", "/players/app.js"):
                content = (DASHBOARD_SCRIPT if path.startswith("/stats") else PLAYERS_SCRIPT).read_bytes()
                content_type = "text/javascript; charset=utf-8"
            elif path in ("/stats/data.json", "/api/players", "/players/battles.json", "/players/battle.json"):
                if path == "/players/battles.json":
                    data = list_battles(DATABASE, query, MODES)
                elif path == "/players/battle.json":
                    data = battle_details(DATABASE, query, self.server.public_research)
                    if data is None:
                        self.reply(404)
                        return
                else:
                    data = dashboard_data(query, private=path == "/stats/data.json")
                content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                content_type = "application/json; charset=utf-8"
            elif path in ("/stats", "/stats/"):
                content = STATS_PAGE.read_bytes() if STATS_PAGE.is_file() else stats_page(query)
                content_type = "text/html; charset=utf-8"
            elif path in ("/players", "/players/"):
                content = PLAYERS_PAGE.read_bytes()
                content_type = "text/html; charset=utf-8"
            else:
                self.reply(404)
                return
        except InvalidBattleQuery:
            self.reply(400)
            return
        except (OSError, sqlite3.Error):
            self.reply(503)
            return
        self.close_connection = True
        self.send_response_only(200)
        self.send_header("Cache-Control", "private, no-store" if path.startswith(("/stats", "/internal/")) else "public, max-age=60")
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if send_body:
            self.wfile.write(content)

    def do_POST(self):
        if self.path != PATH:
            self.reply(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        is_summary = self.headers.get_content_type() == "application/json"
        if length < 1:
            self.reply(400)
            return
        if length > (MAX_MATCH_BYTES if is_summary else MAX_START_BYTES):
            self.reply(413 if is_summary else 400)
            return
        try:
            payload = self.rfile.read(length)
        except OSError:
            self.reply(400)
            return
        if len(payload) != length:
            self.reply(400)
            return
        # Schema3 is dispatched explicitly and never falls through to legacy.
        schema3_header = self.headers.get("X-WZ-Telemetry-Schema") == "3"
        schema3_body = False
        if is_summary:
            try:
                probe = json.loads(payload.decode("utf-8"))
                schema3_body = isinstance(probe, dict) and type(probe.get("schema")) is int and probe.get("schema") == 3
            except (ValueError, RecursionError):
                pass
        if schema3_header or schema3_body:
            try:
                status, receipt = ingest_v3(DATABASE, payload, self.server.known_maps)
            except V3Rejected as error:
                self.reply_json(error.status, {"schema":3,"env":"production","committed":False,"error":error.code})
            except sqlite3.Error:
                self.reply_json(503, {"schema":3,"env":"production","committed":False,"error":"storage_unavailable"})
            else:
                self.reply_json(status, receipt)
            return
        match = summary = mode = None
        is_match = False
        try:
            if is_summary:
                data = json.loads(payload.decode("utf-8"))
                is_match = isinstance(data, dict) and "schema" in data
                if is_match:
                    match = parse_match(data, self.server.known_maps, MODES, DIFFICULTIES)
                elif length <= MAX_SUMMARY_BYTES:
                    summary = parse_summary(data, self.server.known_maps)
            else:
                mode = PAYLOADS.get(payload)
        except (ValueError, RecursionError):
            self.reply(422 if is_match else 400)
            return
        if match is None and summary is None and mode is None:
            self.reply(400)
            return
        try:
            with closing(sqlite3.connect(DATABASE, timeout=2)) as database, database:
                if match is not None:
                    store_match(database, match)
                elif summary is not None:
                    increment_sessions(database, day(), *summary)
                else:
                    increment_starts(database, day(), mode)
        except MatchConflict:
            self.reply(409)
            return
        except sqlite3.Error:
            self.reply(503)
            return
        self.reply(204)

    def reply_json(self, status, payload):
        content = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
        self.close_connection = True
        self.send_response_only(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def reply(self, status):
        self.close_connection = True
        self.send_response_only(status)
        if status != 204:
            self.send_header("Content-Length", "0")
        self.end_headers()


def report():
    totals = {day(): dict.fromkeys(MODES, 0)}
    with closing(sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)) as database:
        for date, mode, count in database.execute("SELECT day, mode, starts FROM mode_totals ORDER BY day DESC"):
            if mode in MODES:
                totals.setdefault(date, dict.fromkeys(MODES, 0))[mode] = count
    print(json.dumps(totals, indent=2))


def main():
    global DATABASE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--database", type=Path, default=Path(DATABASE))
    parser.add_argument("--port", type=int, default=8796)
    args = parser.parse_args()
    if not args.database.is_absolute() or not 1 <= args.port <= 65535:
        parser.error("Absolute database path and valid loopback port required")
    DATABASE = str(args.database)
    if args.report:
        report()
        return
    initialise_database()
    known_maps = json.loads(STATS_MAPS.read_text(encoding="utf-8"))
    with ThreadingHTTPServer(("127.0.0.1", args.port), ModeCountHandler) as server:
        server.known_maps = {mode: frozenset(names) for mode, names in known_maps.items()}
        server.public_research = json.loads(PUBLIC_RESEARCH.read_text(encoding="utf-8"))
        server.serve_forever()


if __name__ == "__main__":
    main()
