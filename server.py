from __future__ import annotations

import json
import os
import re
import html
import sqlite3
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parent
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

SPORT_KEYWORDS = {
    "nba", "nfl", "mlb", "nhl", "ufc", "mma", "soccer", "football", "tennis",
    "golf", "boxing", "f1", "formula", "cricket", "rugby", "wnba", "ncaa",
    "basketball", "baseball", "hockey",
}
ESPORT_KEYWORDS = {
    "esports", "e-sports", "league of legends", "lol", "cs2", "counter-strike",
    "counter strike", "valorant", "dota", "dota 2", "overwatch", "call of duty",
    "rocket league", "fortnite", "lck", "lcs", "lec", "lan",
}
ESPORT_CATEGORIES = [
    {"code": "lpl", "label": "LPL", "labelZh": "LPL", "keywords": ("lpl",)},
    {"code": "lck", "label": "LCK", "labelZh": "LCK", "keywords": ("lck",)},
    {"code": "lec", "label": "LEC", "labelZh": "LEC", "keywords": ("lec",)},
    {"code": "lcs", "label": "LCS", "labelZh": "LCS", "keywords": ("lcs",)},
    {
        "code": "lol",
        "label": "League of Legends",
        "labelZh": "英雄联盟",
        "keywords": ("league of legends", "lol", "msi", "worlds"),
    },
    {
        "code": "cs2",
        "label": "CS2",
        "labelZh": "CS2",
        "keywords": ("cs2", "counter-strike", "counter strike", "iem", "blast", "esl"),
    },
    {"code": "valorant", "label": "Valorant", "labelZh": "无畏契约", "keywords": ("valorant", "vct")},
    {"code": "dota2", "label": "Dota 2", "labelZh": "Dota 2", "keywords": ("dota 2", "dota2", "dota")},
    {"code": "overwatch", "label": "Overwatch", "labelZh": "守望先锋", "keywords": ("overwatch", "owcs")},
    {"code": "cod", "label": "Call of Duty", "labelZh": "使命召唤", "keywords": ("call of duty", "cod league")},
]

CACHE: dict[str, tuple[float, Any]] = {}
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "polymarket_wallets.sqlite"
WATCHLIST_PATH = DATA_DIR / "watchlist_backup.json"
TG_CONFIG_PATH = DATA_DIR / "telegram_config.json"
TG_SENT_PATH = DATA_DIR / "telegram_sent_trades.json"
REFRESH_JOBS: dict[str, dict[str, Any]] = {}
REFRESH_LOCK = threading.Lock()
TG_MONITOR_STARTED = False
MIN_TARGET_PNL = 10_000
TARGET_KINDS = ("sports", "esports")

SPORT_LABELS = {
    "nba": "NBA",
    "nfl": "NFL",
    "mlb": "MLB",
    "nhl": "NHL",
    "wnba": "WNBA",
    "epl": "Premier League",
    "lal": "La Liga",
    "bun": "Bundesliga",
    "fl1": "Ligue 1",
    "sea": "Serie A",
    "ncaab": "NCAAB",
    "cfb": "College Football",
    "ufc": "UFC",
    "mma": "MMA",
    "ipl": "IPL",
}

SPORT_LABELS_ZH = {
    "nba": "NBA",
    "nfl": "NFL",
    "mlb": "MLB",
    "nhl": "冰球",
    "wnba": "WNBA",
    "epl": "英超",
    "lal": "西甲",
    "bun": "德甲",
    "fl1": "法甲",
    "sea": "意甲",
    "ncaab": "NCAAB",
    "cfb": "大学橄榄球",
    "ufc": "UFC",
    "mma": "MMA",
    "ipl": "IPL",
}


def has_phrase(text: str, phrases: set[str]) -> bool:
    for phrase in phrases:
        pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
        if re.search(pattern, text):
            return True
    return False


def cached(key: str, ttl: int, load):
    item = CACHE.get(key)
    now = time.time()
    if item and now - item[0] < ttl:
        return item[1]
    value = load()
    CACHE[key] = (now, value)
    return value


def get_json(url: str, timeout: int = 25) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "accept": "application/json",
            "user-agent": "pm-wallet-lens/0.1",
        },
    )
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                raw = res.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except Exception as exc:
            last_error = exc
            time.sleep(0.35 * (attempt + 1))
    raise RuntimeError(str(last_error or "request failed"))


def get_json_fast(url: str, timeout: int = 8) -> Any:
    req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "pm-wallet-lens/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        raw = res.read().decode("utf-8")
        return json.loads(raw) if raw else None


def api_url(base: str, path: str, params: dict[str, Any]) -> str:
    clean = {k: v for k, v in params.items() if v not in (None, "", [])}
    return base + path + ("?" + urllib.parse.urlencode(clean, doseq=True) if clean else "")


def short(addr: str | None, left: int = 6, right: int = 4) -> str:
    if not addr:
        return "--"
    return addr if len(addr) <= left + right + 3 else f"{addr[:left]}...{addr[-right:]}"


def num(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except Exception:
        return default


def parse_jsonish(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except Exception:
        return value


def parse_time(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        if isinstance(value, (int, float)):
            return int(value / 1000 if value > 1e12 else value)
        text = str(value).replace("Z", "+00:00")
        if " " in text and "+" in text and "T" not in text:
            text = text.replace(" ", "T", 1)
        return int(datetime.fromisoformat(text).timestamp())
    except Exception:
        return None


def db() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS wallets (
            wallet TEXT PRIMARY KEY,
            short TEXT,
            user_name TEXT,
            profile_image TEXT,
            verified INTEGER DEFAULT 0,
            first_seen_ts INTEGER NOT NULL,
            last_seen_ts INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS wallet_profiles (
            wallet TEXT PRIMARY KEY,
            since_ts INTEGER NOT NULL,
            updated_at INTEGER NOT NULL,
            summary_json TEXT NOT NULL,
            profile_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS leaderboard_snapshots (
            period TEXT NOT NULL,
            wallet TEXT NOT NULL,
            rank INTEGER,
            pnl REAL DEFAULT 0,
            volume REAL DEFAULT 0,
            user_name TEXT,
            profile_image TEXT,
            verified INTEGER DEFAULT 0,
            updated_at INTEGER NOT NULL,
            raw_json TEXT NOT NULL,
            PRIMARY KEY (period, wallet)
        );
        CREATE TABLE IF NOT EXISTS position_records (
            wallet TEXT NOT NULL,
            state TEXT NOT NULL,
            asset TEXT,
            condition_id TEXT,
            slug TEXT,
            outcome TEXT,
            end_ts INTEGER DEFAULT 0,
            updated_at INTEGER NOT NULL,
            raw_json TEXT NOT NULL,
            PRIMARY KEY (wallet, state, asset, condition_id, slug, outcome)
        );
        CREATE TABLE IF NOT EXISTS trade_records (
            wallet TEXT NOT NULL,
            tx_hash TEXT NOT NULL,
            asset TEXT,
            condition_id TEXT,
            slug TEXT,
            side TEXT,
            outcome TEXT,
            price REAL DEFAULT 0,
            size REAL DEFAULT 0,
            timestamp INTEGER DEFAULT 0,
            updated_at INTEGER NOT NULL,
            raw_json TEXT NOT NULL,
            PRIMARY KEY (wallet, tx_hash, asset)
        );
        """
    )
    conn.commit()


def upsert_wallet_identity(
    conn: sqlite3.Connection,
    wallet: str,
    user_name: str | None = None,
    profile_image: str | None = None,
    verified: bool = False,
) -> None:
    if not wallet:
        return
    now = int(time.time())
    conn.execute(
        """
        INSERT INTO wallets(wallet, short, user_name, profile_image, verified, first_seen_ts, last_seen_ts)
        VALUES(?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(wallet) DO UPDATE SET
            user_name=COALESCE(excluded.user_name, wallets.user_name),
            profile_image=COALESCE(excluded.profile_image, wallets.profile_image),
            verified=MAX(wallets.verified, excluded.verified),
            last_seen_ts=excluded.last_seen_ts
        """,
        (wallet, short(wallet), user_name, profile_image, 1 if verified else 0, now, now),
    )


def save_profile_to_db(profile: dict) -> None:
    wallet = str(profile.get("wallet") or "").lower()
    if not wallet:
        return
    now = int(time.time())
    with db() as conn:
        upsert_wallet_identity(conn, wallet)
        conn.execute(
            """
            INSERT INTO wallet_profiles(wallet, since_ts, updated_at, summary_json, profile_json)
            VALUES(?, ?, ?, ?, ?)
            ON CONFLICT(wallet) DO UPDATE SET
                since_ts=excluded.since_ts,
                updated_at=excluded.updated_at,
                summary_json=excluded.summary_json,
                profile_json=excluded.profile_json
            """,
            (
                wallet,
                int(num(profile.get("sinceTs"))),
                now,
                json.dumps(profile.get("summary") or {}, ensure_ascii=False),
                json.dumps(profile, ensure_ascii=False),
            ),
        )
        for state, rows in (
            ("open", profile.get("positions") or []),
            ("resolved", profile.get("resolvedPositions") or []),
            ("closed", profile.get("closed") or []),
        ):
            for pos in rows:
                if not isinstance(pos, dict):
                    continue
                conn.execute(
                    """
                    INSERT OR REPLACE INTO position_records
                    (wallet, state, asset, condition_id, slug, outcome, end_ts, updated_at, raw_json)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        wallet,
                        state,
                        str(pos.get("asset") or ""),
                        str(pos.get("conditionId") or ""),
                        str(pos.get("slug") or pos.get("eventSlug") or ""),
                        str(pos.get("outcome") or ""),
                        position_ts(pos),
                        now,
                        json.dumps(pos, ensure_ascii=False),
                    ),
                )
        for trade in profile.get("trades") or []:
            if not isinstance(trade, dict):
                continue
            tx_hash = str(trade.get("transactionHash") or trade.get("txHash") or "")
            if not tx_hash:
                continue
            conn.execute(
                """
                INSERT OR REPLACE INTO trade_records
                (wallet, tx_hash, asset, condition_id, slug, side, outcome, price, size, timestamp, updated_at, raw_json)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    wallet,
                    tx_hash,
                    str(trade.get("asset") or ""),
                    str(trade.get("conditionId") or ""),
                    str(trade.get("slug") or trade.get("eventSlug") or ""),
                    str(trade.get("side") or ""),
                    str(trade.get("outcome") or ""),
                    num(trade.get("price")),
                    num(trade.get("size")),
                    int(num(trade.get("timestamp"))),
                    now,
                    json.dumps(trade, ensure_ascii=False),
                ),
            )
        conn.commit()


def load_profile_from_db(wallet: str, since_ts: int | None = None, period: str = "month") -> dict | None:
    since_ts = since_ts or DEFAULT_SINCE_TS
    if not DB_PATH.exists():
        return None
    with db() as conn:
        row = conn.execute("SELECT profile_json FROM wallet_profiles WHERE wallet=?", (wallet.lower(),)).fetchone()
    if not row:
        return None
    try:
        profile = json.loads(row["profile_json"])
        if int(num(profile.get("sinceTs"))) <= since_ts:
            profile["officialLeaderboard"] = wallet_leaderboard_stats(wallet, period)
            return profile
    except Exception:
        return None
    return None


def save_leaderboard_to_db(period: str, rows: list[dict]) -> None:
    now = int(time.time())
    with db() as conn:
        for row in rows:
            wallet = str(row.get("proxyWallet") or "").lower()
            if not wallet:
                continue
            user_name = row.get("userName") or short(wallet)
            profile_image = row.get("profileImage") or ""
            verified = bool(row.get("verifiedBadge"))
            upsert_wallet_identity(conn, wallet, user_name, profile_image, verified)
            conn.execute(
                """
                INSERT INTO leaderboard_snapshots
                (period, wallet, rank, pnl, volume, user_name, profile_image, verified, updated_at, raw_json)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(period, wallet) DO UPDATE SET
                    rank=excluded.rank,
                    pnl=excluded.pnl,
                    volume=excluded.volume,
                    user_name=excluded.user_name,
                    profile_image=excluded.profile_image,
                    verified=excluded.verified,
                    updated_at=excluded.updated_at,
                    raw_json=excluded.raw_json
                """,
                (
                    period,
                    wallet,
                    int(num(row.get("rank"))),
                    num(row.get("pnl")),
                    num(row.get("vol")),
                    user_name,
                    profile_image,
                    1 if verified else 0,
                    now,
                    json.dumps(row, ensure_ascii=False),
                ),
            )
        conn.commit()


def load_leaderboard_from_db(period: str, limit: int = 80) -> list[dict]:
    if not DB_PATH.exists():
        return []
    with db() as conn:
        rows = conn.execute(
            """
            SELECT raw_json FROM leaderboard_snapshots
            WHERE period=?
            ORDER BY pnl DESC
            LIMIT ?
            """,
            (period, limit),
        ).fetchall()
    out = []
    for row in rows:
        try:
            out.append(json.loads(row["raw_json"]))
        except Exception:
            continue
    return out


def wallet_leaderboard_stats(wallet: str, period: str = "month") -> dict:
    if not DB_PATH.exists():
        return {"period": period if period in ("week", "month", "all") else "month"}
    period = period if period in ("week", "month", "all") else "month"
    with db() as conn:
        row = conn.execute(
            """
            SELECT period, rank, pnl, volume, updated_at
            FROM leaderboard_snapshots
            WHERE wallet=? AND period=?
            """,
            (wallet.lower(), period),
        ).fetchone()
    if not row:
        try:
            leaderboard_rows(50 if period == "all" else 500, period)
            with db() as conn:
                row = conn.execute(
                    """
                    SELECT period, rank, pnl, volume, updated_at
                    FROM leaderboard_snapshots
                    WHERE wallet=? AND period=?
                    """,
                    (wallet.lower(), period),
                ).fetchone()
        except Exception:
            row = None
    return dict(row) if row else {"period": period, "rank": None, "pnl": None, "volume": None, "updated_at": None}


def target_activity(summary: dict) -> dict:
    by_kind = summary.get("byKind") or {}
    sports = by_kind.get("sports") or {}
    esports = by_kind.get("esports") or {}
    count = int(num(sports.get("count"))) + int(num(esports.get("count")))
    pnl = num(sports.get("pnl")) + num(esports.get("pnl"))
    bought = num(sports.get("bought")) + num(esports.get("bought"))
    return {"count": count, "pnl": pnl, "bought": bought, "hasTarget": count > 0}


def db_status() -> dict:
    if not DB_PATH.exists():
        return {"path": str(DB_PATH), "exists": False, "wallets": 0, "positions": 0, "trades": 0, "leaderboardRows": 0}
    with db() as conn:
        counts = {
            "wallets": conn.execute("SELECT COUNT(*) FROM wallets").fetchone()[0],
            "profiles": conn.execute("SELECT COUNT(*) FROM wallet_profiles").fetchone()[0],
            "positions": conn.execute("SELECT COUNT(*) FROM position_records").fetchone()[0],
            "trades": conn.execute("SELECT COUNT(*) FROM trade_records").fetchone()[0],
            "leaderboardRows": conn.execute("SELECT COUNT(*) FROM leaderboard_snapshots").fetchone()[0],
        }
    return {"path": str(DB_PATH), "exists": True, **counts}


def event_text(event: dict) -> str:
    bits: list[str] = []
    for key in ("title", "ticker", "slug", "description", "category"):
        if event.get(key):
            bits.append(str(event.get(key)))
    for tag in event.get("tags") or []:
        if isinstance(tag, dict):
            bits.append(str(tag.get("label") or tag.get("slug") or tag.get("name") or ""))
        else:
            bits.append(str(tag))
    for market in event.get("markets") or []:
        if isinstance(market, dict):
            bits.append(str(market.get("question") or market.get("title") or ""))
    return " ".join(bits).lower()


def infer_esport_category(event: dict) -> dict | None:
    text = event_text(event)
    for category in ESPORT_CATEGORIES:
        if any(keyword in text for keyword in category["keywords"]):
            return {
                "code": category["code"],
                "label": category["label"],
                "labelZh": category["labelZh"],
                "image": event.get("image") or event.get("icon"),
            }
    return None


def classify_event(event: dict) -> str:
    text = event_text(event)
    if has_phrase(text, ESPORT_KEYWORDS):
        return "esports"
    if has_phrase(text, SPORT_KEYWORDS):
        return "sports"
    return "other"


def classify_market(market: dict) -> str:
    text = " ".join(
        str(market.get(k) or "") for k in ("question", "title", "slug", "description")
    ).lower()
    if any(w in text for w in ("winner", " win ", " win?", " win on", "beat", "moneyline")):
        return "moneyline"
    if any(w in text for w in ("over", "under", "total", "points", "goals", "maps")):
        return "total"
    if any(w in text for w in ("score", "touchdown", "rebounds", "assists", "kills", "player", "goal scorer")):
        return "player_props"
    if any(w in text for w in ("spread", "handicap", "cover")) or re.search(r"(?<!\d)[\+\-]\d+(\.\d+)?(?!\d)", text):
        return "spread"
    return "other"


def get_sports_tags() -> list[dict]:
    def load():
        try:
            data = get_json(GAMMA_API + "/sports")
        except Exception:
            return []
        return data if isinstance(data, list) else []

    return cached("sports-tags", 3600, load)


def sports_catalog() -> list[dict]:
    out: list[dict] = []
    for sport in get_sports_tags():
        code = str(sport.get("sport") or "").strip().lower()
        sid = str(sport.get("series") or "").strip()
        if not code or not sid:
            continue
        out.append({
            "code": code,
            "series": sid,
            "label": SPORT_LABELS.get(code, code.upper()),
            "labelZh": SPORT_LABELS_ZH.get(code, SPORT_LABELS.get(code, code.upper())),
            "image": sport.get("image"),
        })
    return out


def esports_catalog() -> list[dict]:
    return [
        {
            "code": item["code"],
            "series": "",
            "label": item["label"],
            "labelZh": item["labelZh"],
            "image": None,
            "kind": "esports",
        }
        for item in ESPORT_CATEGORIES
    ]


def sport_series_ids(sport_code: str = "all") -> list[dict]:
    items = sports_catalog()
    if sport_code and sport_code != "all":
        items = [item for item in items if item.get("code") == sport_code]
    return items


def leagues_data() -> dict:
    leagues = sports_catalog()
    for league in leagues:
        league["kind"] = "sports"
    priority = ["nba", "mlb", "nfl", "nhl", "wnba", "epl", "lal", "bun", "fl1", "sea", "ufc", "ipl"]
    leagues.sort(key=lambda item: (priority.index(item["code"]) if item["code"] in priority else 999, item["label"]))
    esports = esports_catalog()
    return {"updatedAt": int(time.time()), "leagues": leagues + esports, "sports": leagues, "esports": esports}


def fetch_events(kind: str = "sports", status: str = "active", query: str = "", limit: int = 80, sport: str = "all") -> dict:
    kind = kind if kind in ("sports", "esports", "all") else "sports"
    status = status if status in ("active", "closed", "all") else "active"
    query_l = query.lower().strip()
    sport = re.sub(r"[^a-z0-9]", "", (sport or "all").lower()) or "all"

    def load():
        active = "true" if status == "active" else None
        closed = "true" if status == "closed" else "false" if status == "active" else None
        events: list[dict] = []
        sport_by_slug: dict[str, dict] = {}
        if kind == "sports":
            for sport_item in sport_series_ids(sport)[:36]:
                series_id = sport_item["series"]
                params = {
                    "series_id": series_id,
                    "active": active,
                    "closed": closed,
                    "limit": 12,
                    "order": "volume_24hr",
                    "ascending": "false",
                }
                try:
                    data = get_json(api_url(GAMMA_API, "/events", params), timeout=12)
                except Exception:
                    continue
                batch = data if isinstance(data, list) else data.get("events", []) if isinstance(data, dict) else []
                for item in batch:
                    if isinstance(item, dict):
                        events.append(item)
                        sport_by_slug[str(item.get("slug") or item.get("id") or "")] = sport_item
                if len(events) >= limit * 3:
                    break
        elif kind == "esports":
            params = {
                "tag_slug": "esports",
                "active": active,
                "closed": closed,
                "limit": min(max(limit * 3, 80), 200),
                "order": "volume_24hr",
                "ascending": "false",
            }
            data = get_json(api_url(GAMMA_API, "/events", params))
            events = data if isinstance(data, list) else data.get("events", []) if isinstance(data, dict) else []
            for item in events:
                if isinstance(item, dict):
                    category = infer_esport_category(item)
                    if category:
                        sport_by_slug[str(item.get("slug") or item.get("id") or "")] = category
        else:
            params = {
                "active": active,
                "closed": closed,
                "limit": min(max(limit * 3, 80), 200),
                "order": "volume_24hr",
                "ascending": "false",
            }
            data = get_json(api_url(GAMMA_API, "/events", params))
            events = data if isinstance(data, list) else data.get("events", []) if isinstance(data, dict) else []
        rows = []
        seen: set[str] = set()
        for event in events:
            if not isinstance(event, dict):
                continue
            cls = classify_event(event)
            if kind != "all" and cls != kind:
                continue
            if query_l and query_l not in event_text(event):
                continue
            slug = str(event.get("slug") or event.get("id") or "")
            if slug in seen:
                continue
            subcat = sport_by_slug.get(slug)
            if kind == "esports" and sport != "all":
                if not subcat or subcat.get("code") != sport:
                    continue
            seen.add(slug)
            rows.append(normalize_event(event, cls, subcat))
            if len(rows) >= limit:
                break
        rows.sort(key=lambda item: (0 if item.get("status") == "live" else 1, -(item.get("volume24hr") or 0), -(item.get("volume") or 0)))
        return {"updatedAt": int(time.time()), "kind": kind, "status": status, "sport": sport, "events": rows}

    cache_key = f"events:{kind}:{status}:{query_l}:{limit}:{sport}"
    return cached(cache_key, 45, load)


def normalize_event(event: dict, kind: str | None = None, sport_hint: dict | None = None) -> dict:
    markets = [m for m in event.get("markets") or [] if isinstance(m, dict)]
    game_ts = None
    for market in markets:
        game_ts = parse_time(market.get("gameStartTime") or market.get("startDate") or market.get("endDate"))
        if game_ts:
            break
    if game_ts is None:
        game_ts = parse_time(event.get("gameStartTime") or event.get("startDate") or event.get("endDate"))
    now = int(time.time())
    closed = bool(event.get("closed"))
    status = "closed" if closed else "live" if game_ts and game_ts <= now else "pre-game"
    sport_code = (sport_hint or {}).get("code")
    label = (sport_hint or {}).get("label")
    label_zh = (sport_hint or {}).get("labelZh")
    logo = (sport_hint or {}).get("image") or event.get("image") or event.get("icon")
    return {
        "id": event.get("id"),
        "slug": event.get("slug"),
        "title": event.get("title") or event.get("ticker") or event.get("slug") or "Untitled event",
        "titleZh": event.get("titleZh") or event.get("title_zh") or event.get("translatedTitle"),
        "category": event.get("category"),
        "kind": kind or classify_event(event),
        "sport": sport_code,
        "league": label,
        "leagueZh": label_zh,
        "image": logo,
        "logo": logo,
        "startDate": event.get("startDate") or event.get("start_date"),
        "gameStartTime": game_ts,
        "endDate": event.get("endDate") or event.get("end_date"),
        "volume": num(event.get("volume")),
        "volume24hr": num(event.get("volume24hr") or event.get("volume_24hr")),
        "liquidity": num(event.get("liquidity")),
        "marketsCount": len(markets),
        "closed": closed,
        "active": bool(event.get("active")),
        "status": status,
        "url": f"https://polymarket.com/event/{event.get('slug')}" if event.get("slug") else None,
    }


def fetch_event_by_slug(slug: str) -> dict:
    slug = slug.strip()

    def load():
        data = get_json(api_url(GAMMA_API, "/events", {"slug": slug}))
        event = data[0] if isinstance(data, list) and data else data if isinstance(data, dict) else None
        if not event:
            data = get_json(GAMMA_API + "/events/slug/" + urllib.parse.quote(slug))
            event = data if isinstance(data, dict) else None
        if not event:
            raise RuntimeError("event not found")
        markets = []
        for market in event.get("markets") or []:
            if isinstance(market, dict):
                markets.append(normalize_market(market))
        return {
            "updatedAt": int(time.time()),
            "event": normalize_event(event),
            "markets": markets,
            "wallets": aggregate_event_wallets(markets),
        }

    return cached(f"event:{slug}", 25, load)


def normalize_market(market: dict) -> dict:
    outcomes = parse_jsonish(market.get("outcomes")) or []
    outcome_prices = parse_jsonish(market.get("outcomePrices")) or parse_jsonish(market.get("outcome_prices")) or []
    clob_ids = parse_jsonish(market.get("clobTokenIds")) or parse_jsonish(market.get("clob_token_ids")) or []
    if not isinstance(outcomes, list):
        outcomes = []
    if not isinstance(outcome_prices, list):
        outcome_prices = []
    if not isinstance(clob_ids, list):
        clob_ids = []
    condition_id = market.get("conditionId") or market.get("condition_id")
    tokens = []
    for idx, outcome in enumerate(outcomes):
        tokens.append(
            {
                "outcome": str(outcome),
                "price": num(outcome_prices[idx], None) if idx < len(outcome_prices) else None,
                "asset": str(clob_ids[idx]) if idx < len(clob_ids) else None,
                "index": idx,
            }
        )
    return {
        "id": market.get("id"),
        "slug": market.get("slug"),
        "question": market.get("question") or market.get("title") or market.get("slug") or "Untitled market",
        "conditionId": condition_id,
        "type": classify_market(market),
        "outcomes": tokens,
        "volume": num(market.get("volume")),
        "volume24hr": num(market.get("volume24hr") or market.get("volume_24hr")),
        "liquidity": num(market.get("liquidity")),
        "endDate": market.get("endDate") or market.get("end_date"),
        "closed": bool(market.get("closed")),
        "active": bool(market.get("active")),
        "url": f"https://polymarket.com/market/{market.get('slug')}" if market.get("slug") else None,
    }


def chart_label(market: dict, token: dict) -> str:
    outcome = str(token.get("outcome") or "").strip()
    question = str(market.get("question") or "").strip()
    if outcome and outcome.lower() not in ("yes", "no"):
        return outcome
    if " end in a draw" in question.lower():
        return "Draw"
    label = re.sub(r"^will\s+", "", question, flags=re.I)
    label = re.sub(r"\s+win(\s+on\s+\d{4}-\d{2}-\d{2})?\??$", "", label, flags=re.I)
    label = re.sub(r"\?$", "", label).strip()
    return label or outcome or question or "Market"


def normalized_market_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def excluded_chart_market(question: str) -> bool:
    text = str(question or "").lower()
    blocked = (
        "spread", "total", " o/u", "over/under", "over ", "under ", "1h", "1st half",
        "first half", "halftime", "exact score", "correct score", "margin",
        "team to score", "first to score", "player", "points", "rebounds", "assists",
        "hits", "runs", "strikeouts", "home runs", "round", "map ", "game ",
    )
    return any(term in text for term in blocked)


def main_chart_candidates(event: dict, markets: list[dict]) -> list[dict]:
    event_title = str(event.get("title") or "")
    event_key = normalized_market_text(event_title)
    candidates: list[dict] = []

    for market in sorted(markets, key=lambda item: item.get("volume") or 0, reverse=True):
        question = str(market.get("question") or "")
        outcomes = [o for o in market.get("outcomes") or [] if o.get("asset")]
        outcome_names = {str(o.get("outcome") or "").strip().lower() for o in outcomes}
        if len(outcomes) not in (2, 3):
            continue
        if outcome_names in ({"yes", "no"}, {"over", "under"}, {"odd", "even"}):
            continue
        if excluded_chart_market(question):
            continue
        q_key = normalized_market_text(question)
        direct_title_match = bool(event_key and (q_key == event_key or q_key.startswith(event_key)))
        title_like = " vs " in question.lower() or " vs. " in question.lower()
        if direct_title_match or title_like:
            return [{"market": market, "token": token} for token in outcomes[:3]]

    for market in sorted(markets, key=lambda item: item.get("volume") or 0, reverse=True):
        question = str(market.get("question") or "")
        if excluded_chart_market(question):
            continue
        question_l = question.lower()
        is_win = bool(re.match(r"^will .+ win on \d{4}-\d{2}-\d{2}\??$", question_l))
        is_draw = " end in a draw" in question_l or question_l.endswith(" draw?")
        if not (is_win or is_draw):
            continue
        yes_token = next(
            (o for o in market.get("outcomes") or [] if str(o.get("outcome") or "").lower() == "yes" and o.get("asset")),
            None,
        )
        if yes_token:
            candidates.append({"market": market, "token": yes_token, "label": "Draw" if is_draw else None})
        if len(candidates) >= 3:
            break

    return candidates


def prices_history(asset_id: str, interval: str = "max", start_ts: int | None = None, end_ts: int | None = None) -> list[dict]:
    if not asset_id:
        return []
    params = {
        "market": asset_id,
        "interval": interval,
        "fidelity": 60,
    }
    if start_ts:
        params["startTs"] = start_ts
    if end_ts:
        params["endTs"] = end_ts
    data = get_json(api_url(CLOB_API, "/prices-history", params), timeout=20)
    history = data.get("history", []) if isinstance(data, dict) else []
    out = []
    for point in history:
        if not isinstance(point, dict):
            continue
        ts = parse_time(point.get("t")) or int(num(point.get("t")))
        price = num(point.get("p"), None)
        if ts and price is not None:
            out.append({"t": ts, "p": price})
    return out


def event_chart(slug: str) -> dict:
    def load():
        event_data = fetch_event_by_slug(slug)
        markets = event_data.get("markets", [])
        event = event_data.get("event") or {}
        end_ts = int(time.time())
        start_ts = None
        if event.get("gameStartTime"):
            start_ts = int(event["gameStartTime"]) - 14 * 86400
        candidates = main_chart_candidates(event, markets)

        series = []
        colors = ["#2f6bff", "#e13b3f", "#8c98a7"]
        for idx, item in enumerate(candidates[:3]):
            token = item["token"]
            market = item["market"]
            history = prices_history(str(token.get("asset")), "max", start_ts=start_ts, end_ts=end_ts)
            if not history:
                history = prices_history(str(token.get("asset")), "max")
            if not history:
                continue
            series.append({
                "label": item.get("label") or chart_label(market, token),
                "asset": token.get("asset"),
                "outcome": token.get("outcome"),
                "market": market.get("question"),
                "color": colors[idx % len(colors)],
                "points": history[-240:],
                "current": history[-1]["p"] if history else token.get("price"),
            })
        return {
            "updatedAt": int(time.time()),
            "event": event_data.get("event"),
            "series": series,
        }

    return cached(f"chart:{slug}", 120, load)


def market_positions(condition_id: str) -> list[dict]:
    if not condition_id:
        return []
    data = get_json(api_url(DATA_API, "/v1/market-positions", {"market": condition_id}))
    rows: list[dict] = []
    buckets = data if isinstance(data, list) else []
    for bucket in buckets:
        if not isinstance(bucket, dict):
            continue
        for pos in bucket.get("positions") or []:
            if isinstance(pos, dict):
                rows.append(pos)
    return rows


def trades_for_market(condition_id: str, limit: int = 100) -> list[dict]:
    if not condition_id:
        return []
    data = get_json(api_url(DATA_API, "/trades", {"market": condition_id, "limit": limit}))
    return data if isinstance(data, list) else data.get("trades", []) if isinstance(data, dict) else []


def normalize_position(pos: dict, market: dict) -> dict:
    wallet = (pos.get("proxyWallet") or pos.get("user") or pos.get("address") or "").lower()
    return {
        "wallet": wallet,
        "short": short(wallet),
        "name": pos.get("name"),
        "profileImage": pos.get("profileImage"),
        "verified": bool(pos.get("verified")),
        "market": market.get("question"),
        "marketSlug": market.get("slug"),
        "conditionId": pos.get("conditionId") or market.get("conditionId"),
        "asset": pos.get("asset"),
        "outcome": pos.get("outcome"),
        "outcomeIndex": pos.get("outcomeIndex"),
        "avgPrice": num(pos.get("avgPrice")),
        "size": num(pos.get("size")),
        "currPrice": num(pos.get("currPrice") or pos.get("curPrice")),
        "currentValue": num(pos.get("currentValue")),
        "cashPnl": num(pos.get("cashPnl")),
        "realizedPnl": num(pos.get("realizedPnl")),
        "totalPnl": num(pos.get("totalPnl")),
        "totalBought": num(pos.get("totalBought")),
        "type": market.get("type"),
    }


def aggregate_event_wallets(markets: list[dict]) -> list[dict]:
    grouped: dict[str, dict] = {}
    for market in markets[:24]:
        condition_id = market.get("conditionId")
        if not condition_id:
            continue
        try:
            positions = market_positions(condition_id)
        except Exception:
            continue
        market["positions"] = [normalize_position(p, market) for p in positions]
        for row in market["positions"]:
            wallet = row.get("wallet")
            if not wallet:
                continue
            agg = grouped.setdefault(
                wallet,
                {
                    "wallet": wallet,
                    "short": short(wallet),
                    "positions": 0,
                    "markets": set(),
                    "outcomes": {},
                    "size": 0.0,
                    "currentValue": 0.0,
                    "totalBought": 0.0,
                    "cashPnl": 0.0,
                    "realizedPnl": 0.0,
                    "totalPnl": 0.0,
                    "latestMarket": row.get("market"),
                },
            )
            agg["positions"] += 1
            agg["markets"].add(row.get("market"))
            outcome = row.get("outcome") or "Unknown"
            agg["outcomes"][outcome] = agg["outcomes"].get(outcome, 0) + row.get("size", 0)
            for key in ("size", "currentValue", "totalBought", "cashPnl", "realizedPnl", "totalPnl"):
                agg[key] += row.get(key) or 0
    rows = []
    for agg in grouped.values():
        agg["markets"] = len(agg["markets"])
        agg["topOutcome"] = max(agg["outcomes"].items(), key=lambda x: x[1])[0] if agg["outcomes"] else "--"
        rows.append(agg)
    rows.sort(key=lambda item: (item.get("currentValue") or 0, item.get("totalBought") or 0), reverse=True)
    return rows


def event_feed(slug: str, limit: int = 160) -> dict:
    event = fetch_event_by_slug(slug)
    trades: list[dict] = []
    for market in event.get("markets", [])[:28]:
        condition_id = market.get("conditionId")
        if not condition_id:
            continue
        try:
            rows = trades_for_market(condition_id, limit=40)
        except Exception:
            continue
        for trade in rows:
            if not isinstance(trade, dict):
                continue
            wallet = (trade.get("proxyWallet") or trade.get("trader") or trade.get("user") or "").lower()
            trades.append(
                {
                    "wallet": wallet,
                    "short": short(wallet),
                    "market": market.get("question"),
                    "marketSlug": market.get("slug"),
                    "conditionId": condition_id,
                    "type": market.get("type"),
                    "outcome": trade.get("outcome") or trade.get("outcomeName"),
                    "side": trade.get("side") or trade.get("tradeType") or trade.get("type"),
                    "price": num(trade.get("price")),
                    "size": num(trade.get("size")),
                    "value": num(trade.get("size")) * num(trade.get("price")),
                    "timestamp": int(num(trade.get("timestamp") or trade.get("createdAt"))),
                    "transactionHash": trade.get("transactionHash") or trade.get("txHash"),
                    "asset": trade.get("asset"),
                }
            )
    trades.sort(key=lambda item: item.get("timestamp") or 0, reverse=True)
    return {"updatedAt": int(time.time()), "event": event.get("event"), "trades": trades[:limit]}


DEFAULT_SINCE_TS = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp())


def position_ts(pos: dict) -> int:
    return (
        parse_time(pos.get("endDate") or pos.get("endDateIso"))
        or parse_time(pos.get("createdAt"))
        or parse_time(pos.get("timestamp"))
        or 0
    )


def filter_since(rows: list[dict], since_ts: int = DEFAULT_SINCE_TS) -> list[dict]:
    return [row for row in rows if position_ts(row) >= since_ts or not position_ts(row)]


def position_amount(pos: dict) -> float:
    initial = num(pos.get("initialValue"), None)
    if initial is not None:
        return initial
    avg = num(pos.get("avgPrice"))
    size = num(pos.get("size"))
    if avg and size:
        return avg * size
    return num(pos.get("totalBought"))


def league_from_position(pos: dict) -> str:
    text = " ".join(str(pos.get(k) or "") for k in ("title", "slug", "eventSlug")).lower()
    for category in ESPORT_CATEGORIES:
        if any(keyword in text for keyword in category["keywords"]):
            return category["label"]
    slug = str(pos.get("eventSlug") or pos.get("slug") or "").lower()
    prefix = slug.split("-")[0] if slug else ""
    if prefix in SPORT_LABELS:
        return SPORT_LABELS[prefix]
    if has_phrase(text, SPORT_KEYWORDS):
        return "Sports"
    if has_phrase(text, ESPORT_KEYWORDS):
        return "Esports"
    return "Other"


def wallet_profile(address: str, limit: int = 250, since_ts: int = DEFAULT_SINCE_TS, period: str = "month") -> dict:
    address = address.lower().strip()
    if not re.fullmatch(r"0x[a-fA-F0-9]{40}", address):
        raise RuntimeError("invalid wallet")

    def load():
        db_profile = load_profile_from_db(address, since_ts, period)
        try:
            positions = get_json(api_url(DATA_API, "/positions", {"user": address, "limit": limit}))
            closed = get_json(api_url(DATA_API, "/closed-positions", {"user": address, "limit": limit}))
            trades = get_json(api_url(DATA_API, "/trades", {"user": address, "limit": limit}))
        except Exception:
            if db_profile:
                return db_profile
            raise
        if not isinstance(positions, list):
            positions = []
        if not isinstance(closed, list):
            closed = []
        if not isinstance(trades, list):
            trades = trades.get("trades", []) if isinstance(trades, dict) else []
        positions = filter_since(positions, since_ts)
        closed = filter_since(closed, since_ts)

        now = int(time.time())

        def ended_position(pos: dict) -> bool:
            end_ts = parse_time(pos.get("endDate") or pos.get("endDateIso"))
            if not end_ts:
                return bool(pos.get("redeemable")) and num(pos.get("currentValue")) == 0
            return end_ts < now and (bool(pos.get("redeemable")) or num(pos.get("currentValue")) == 0)

        resolved_positions = []
        active_positions = []
        for pos in positions:
            if ended_position(pos):
                pos["positionState"] = "resolved_unclaimed"
                resolved_positions.append(pos)
            else:
                pos["positionState"] = "active"
                active_positions.append(pos)

        closed_results = [num(p.get("realizedPnl")) for p in closed]
        resolved_results = [num(p.get("cashPnl") if p.get("cashPnl") is not None else p.get("totalPnl")) for p in resolved_positions]
        all_results = closed_results + resolved_results

        realized = sum(closed_results)
        resolved_pnl = sum(resolved_results)
        adjusted_realized = realized + resolved_pnl
        open_pnl = sum(num(p.get("totalPnl") if p.get("totalPnl") is not None else p.get("cashPnl")) for p in active_positions)
        open_value = sum(num(p.get("currentValue")) for p in active_positions)
        total_bought = sum(num(p.get("totalBought")) for p in active_positions + resolved_positions + closed)
        active_bought = sum(num(p.get("totalBought")) for p in active_positions)
        settled_bought = sum(num(p.get("totalBought")) for p in resolved_positions + closed)
        wins = sum(1 for value in all_results if value > 0)
        losses = sum(1 for value in all_results if value < 0)
        by_kind: dict[str, dict] = {}
        by_league: dict[str, dict] = {}
        league_details: dict[str, dict[str, dict]] = {}
        for p in active_positions + resolved_positions + closed:
            title = " ".join(str(p.get(k) or "") for k in ("title", "slug", "eventSlug")).lower()
            kind = "esports" if has_phrase(title, ESPORT_KEYWORDS) else "sports" if has_phrase(title, SPORT_KEYWORDS) else "other"
            row = by_kind.setdefault(kind, {"count": 0, "pnl": 0.0, "bought": 0.0})
            row["count"] += 1
            row["pnl"] += num(p.get("realizedPnl") or p.get("totalPnl") or p.get("cashPnl"))
            row["bought"] += position_amount(p)
            league = league_from_position(p)
            league_row = by_league.setdefault(
                league,
                {"league": league, "count": 0, "open": 0, "settled": 0, "wins": 0, "losses": 0, "bought": 0.0, "pnl": 0.0},
            )
            league_row["count"] += 1
            amount = position_amount(p)
            league_row["bought"] += amount
            pnl_value = num(p.get("realizedPnl") or p.get("totalPnl") or p.get("cashPnl"))
            league_row["pnl"] += pnl_value
            if p in active_positions:
                league_row["open"] += 1
            else:
                league_row["settled"] += 1
                if pnl_value > 0:
                    league_row["wins"] += 1
                elif pnl_value < 0:
                    league_row["losses"] += 1
            market_title = str(p.get("title") or p.get("slug") or "--")
            outcome = str(p.get("outcome") or "--")
            ts = position_ts(p)
            detail_key = f"{market_title}|{outcome}|{ts}"
            detail = league_details.setdefault(league, {}).setdefault(
                detail_key,
                {
                    "market": market_title,
                    "outcome": outcome,
                    "eventTime": ts,
                    "amount": 0.0,
                    "weightedPrice": 0.0,
                    "size": 0.0,
                    "pnl": 0.0,
                    "latestTs": 0,
                },
            )
            size = num(p.get("size"))
            avg_price = num(p.get("avgPrice"))
            detail["amount"] += amount
            detail["weightedPrice"] += avg_price * max(size, amount, 1)
            detail["size"] += max(size, amount, 1)
            detail["pnl"] += pnl_value
            detail["latestTs"] = max(detail["latestTs"], ts)
        for row in by_league.values():
            decided = row["wins"] + row["losses"]
            row["winRate"] = (row["wins"] / decided * 100) if decided else None
            row["roi"] = (row["pnl"] / row["bought"] * 100) if row["bought"] else None
            details = []
            for detail in league_details.get(row["league"], {}).values():
                detail["avgPrice"] = detail["weightedPrice"] / detail["size"] if detail["size"] else 0
                details.append(detail)
            details.sort(key=lambda item: item.get("latestTs") or 0, reverse=True)
            row["details"] = details

        summary = {
            "openPositions": len(active_positions),
            "resolvedUnclaimedPositions": len(resolved_positions),
            "closedPositions": len(closed),
            "settledPositions": len(closed) + len(resolved_positions),
            "trades": len(trades),
            "realizedPnl": realized,
            "resolvedUnclaimedPnl": resolved_pnl,
            "adjustedRealizedPnl": adjusted_realized,
            "openPnl": open_pnl,
            "openValue": open_value,
            "totalBought": total_bought,
            "activeBought": active_bought,
            "settledBought": settled_bought,
            "wins": wins,
            "losses": losses,
            "winRate": (wins / (wins + losses) * 100) if wins + losses else None,
            "roi": (adjusted_realized / settled_bought * 100) if settled_bought else None,
            "byKind": by_kind,
            "byLeague": sorted(by_league.values(), key=lambda item: (item.get("pnl") or 0, item.get("bought") or 0), reverse=True),
        }
        profile = {
            "updatedAt": int(time.time()),
            "wallet": address,
            "short": short(address),
            "officialLeaderboard": wallet_leaderboard_stats(address, period),
            "summary": summary,
            "sinceTs": since_ts,
            "positions": active_positions,
            "resolvedPositions": resolved_positions,
            "closed": closed,
            "trades": trades,
        }
        save_profile_to_db(profile)
        return profile

    return cached(f"wallet:{address}:{since_ts}:{period}", 60, load)


def refresh_wallet_profile(address: str, limit: int = 250, since_ts: int = DEFAULT_SINCE_TS) -> dict:
    for period in ("week", "month", "all"):
        CACHE.pop(f"wallet:{address.lower()}:{since_ts}:{period}", None)
    return wallet_profile(address, limit=limit, since_ts=since_ts)


def leaderboard_rows(limit: int = 80, period: str = "month") -> list[dict]:
    period = period if period in ("week", "month", "all") else "month"
    try:
        rows: list[dict] = []
        page_size = 50
        for offset in range(0, min(limit, 500), page_size):
            data = get_json_fast(
                api_url(DATA_API, "/v1/leaderboard", {"timePeriod": period, "limit": page_size, "offset": offset}),
                timeout=8,
            )
            batch = data if isinstance(data, list) else []
            rows.extend(batch)
            if len(batch) < page_size or len(rows) >= limit:
                break
        rows = rows[:limit]
        if rows:
            save_leaderboard_to_db(period, rows)
        return rows
    except Exception:
        return load_leaderboard_from_db(period, limit)


def wallets_data(
    sort_key: str = "pnl",
    page: int = 1,
    page_size: int = 10,
    since_ts: int = DEFAULT_SINCE_TS,
    period: str = "month",
) -> dict:
    sort_key = sort_key if sort_key in ("pnl", "winrate", "volume", "roi") else "pnl"
    page = min(max(page, 1), 50)
    page_size = min(max(page_size, 10), 10)
    period = period if period in ("week", "month", "all") else "month"
    fetch_limit = 50 if period == "all" else 500

    def load():
        base = load_leaderboard_from_db(period, fetch_limit) if period == "all" else []
        if not base and period != "all":
            base = leaderboard_rows(fetch_limit, period)
        rows = []
        for row in base[:fetch_limit]:
            wallet = (row.get("proxyWallet") or "").lower()
            if not wallet:
                continue
            profile = load_profile_from_db(wallet, since_ts) or {}
            summary = profile.get("summary") or {}
            has_local = bool(summary)
            local_pnl = num(summary.get("adjustedRealizedPnl"))
            official_pnl = num(row.get("pnl"))
            target = target_activity(summary)
            if official_pnl < MIN_TARGET_PNL:
                continue
            if not has_local or not target["hasTarget"]:
                continue
            rows.append({
                "rank": int(num(row.get("rank"))),
                "wallet": wallet,
                "short": short(wallet),
                "userName": row.get("userName") or short(wallet),
                "profileImage": row.get("profileImage") or "",
                "verified": bool(row.get("verifiedBadge")),
                "officialPnl": official_pnl,
                "officialVolume": num(row.get("vol")),
                "localPnl": local_pnl,
                "pnl": official_pnl,
                "pnlSource": "official",
                "targetPnl": target["pnl"],
                "targetBought": target["bought"],
                "targetCount": target["count"],
                "openPnl": num(summary.get("openPnl")),
                "openPositions": int(num(summary.get("openPositions"))),
                "settledPositions": int(num(summary.get("settledPositions"))),
                "winRate": summary.get("winRate"),
                "roi": summary.get("roi"),
                "localVolume": num(summary.get("totalBought")),
                "volume": num(row.get("vol")),
                "wins": int(num(summary.get("wins"))),
                "losses": int(num(summary.get("losses"))),
                "sampleLow": int(num(summary.get("settledPositions"))) < 10,
            })
        if sort_key == "winrate":
            rows.sort(key=lambda item: (
                1 if (item.get("settledPositions") or 0) >= 10 else 0,
                item.get("winRate") or 0,
                item.get("settledPositions") or 0,
                item.get("pnl") or 0,
            ), reverse=True)
        elif sort_key == "volume":
            rows.sort(key=lambda item: item.get("volume") or 0, reverse=True)
        elif sort_key == "roi":
            rows.sort(key=lambda item: (
                1 if (item.get("settledPositions") or 0) >= 10 else 0,
                item.get("roi") or -999999,
                item.get("settledPositions") or 0,
            ), reverse=True)
        else:
            rows.sort(key=lambda item: item.get("pnl") or 0, reverse=True)
        total = len(rows)
        start = (page - 1) * page_size
        end = start + page_size
        return {
            "updatedAt": int(time.time()),
            "sinceTs": since_ts,
            "sort": sort_key,
            "period": period,
            "page": page,
            "pageSize": page_size,
            "total": total,
            "pages": max(1, (total + page_size - 1) // page_size),
            "rows": rows[start:end],
        }

    return cached(f"wallets:{sort_key}:{page}:{page_size}:{since_ts}:{period}:{fetch_limit}", 180, load)


def sync_wallet_database(period: str = "month", limit: int = 40, since_ts: int = DEFAULT_SINCE_TS) -> dict:
    period = period if period in ("week", "month", "all") else "month"
    limit = min(max(limit, 10), 500)
    rows = leaderboard_rows(limit, period)
    synced = 0
    skipped = 0
    errors = 0
    for row in rows[:limit]:
        wallet = str(row.get("proxyWallet") or "").lower()
        if not wallet:
            continue
        if num(row.get("pnl")) < MIN_TARGET_PNL:
            skipped += 1
            continue
        try:
            profile = refresh_wallet_profile(wallet, limit=180, since_ts=since_ts)
            if target_activity(profile.get("summary") or {})["hasTarget"]:
                synced += 1
            else:
                skipped += 1
        except Exception:
            errors += 1
    return {"ok": True, "period": period, "requested": limit, "synced": synced, "skipped": skipped, "errors": errors, "db": db_status()}


def refresh_wallets_background(period: str = "month", limit: int = 20, since_ts: int = DEFAULT_SINCE_TS) -> dict:
    period = period if period in ("week", "month", "all") else "month"
    limit = min(max(limit, 10), 500)
    key = f"wallets:{period}:{limit}:{since_ts}"
    now = int(time.time())
    with REFRESH_LOCK:
        job = REFRESH_JOBS.get(key)
        if job and job.get("status") == "running":
            return job
        if job and now - int(job.get("finishedAt") or 0) < 90:
            return job
        job = {"id": key, "status": "running", "startedAt": now, "finishedAt": None, "synced": 0, "errors": 0}
        REFRESH_JOBS[key] = job

    def run():
        synced = 0
        errors = 0
        try:
            rows = leaderboard_rows(limit, period)
            for row in rows[:limit]:
                wallet = str(row.get("proxyWallet") or "").lower()
                if not wallet:
                    continue
                if num(row.get("pnl")) < MIN_TARGET_PNL:
                    continue
                try:
                    profile = refresh_wallet_profile(wallet, limit=180, since_ts=since_ts)
                    if target_activity(profile.get("summary") or {})["hasTarget"]:
                        synced += 1
                except Exception:
                    errors += 1
        finally:
            with REFRESH_LOCK:
                job.update({"status": "done", "finishedAt": int(time.time()), "synced": synced, "errors": errors})
                CACHE.clear()

    threading.Thread(target=run, daemon=True).start()
    return job


def refresh_job_status() -> dict:
    with REFRESH_LOCK:
        jobs = list(REFRESH_JOBS.values())
    jobs.sort(key=lambda item: int(item.get("startedAt") or 0), reverse=True)
    return {"jobs": jobs[:10]}


def read_json_file(path: Path, default: Any) -> Any:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default
    return default


def write_json_file(path: Path, payload: Any) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def watchlist_payload() -> dict:
    data = read_json_file(WATCHLIST_PATH, {"wallets": {}, "notes": {}, "updatedAt": None})
    return data if isinstance(data, dict) else {"wallets": {}, "updatedAt": None}


def telegram_config() -> dict:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    file_conf = read_json_file(TG_CONFIG_PATH, {})
    if not token:
        token = str(file_conf.get("botToken") or "").strip()
    if not chat_id:
        chat_id = str(file_conf.get("chatId") or "").strip()
    return {"botToken": token, "chatId": chat_id}


def telegram_api(method: str, params: dict[str, Any] | None = None) -> Any:
    conf = telegram_config()
    token = conf.get("botToken")
    if not token:
        raise RuntimeError("missing telegram bot token")
    return get_json(api_url(f"https://api.telegram.org/bot{token}", "/" + method, params or {}), timeout=15)


def tg_status() -> dict:
    conf = telegram_config()
    out = {"configPath": str(TG_CONFIG_PATH), "hasToken": bool(conf.get("botToken")), "chatId": conf.get("chatId") or ""}
    if out["hasToken"] and not out["chatId"]:
        try:
            data = telegram_api("getUpdates")
            updates = data.get("result") or []
            for item in reversed(updates):
                chat = ((item.get("message") or {}).get("chat") or {})
                if chat.get("id"):
                    conf["chatId"] = str(chat["id"])
                    write_json_file(TG_CONFIG_PATH, {"botToken": conf["botToken"], "chatId": conf["chatId"]})
                    out["chatId"] = conf["chatId"]
                    break
        except Exception as exc:
            out["error"] = str(exc)
    return out


def send_telegram_message(text: str) -> bool:
    conf = telegram_config()
    if not conf.get("botToken") or not conf.get("chatId"):
        return False
    telegram_api("sendMessage", {"chat_id": conf["chatId"], "text": text, "parse_mode": "HTML", "disable_web_page_preview": "true"})
    return True


def trade_kind_label(trade: dict) -> tuple[str, bool]:
    text = " ".join(str(trade.get(k) or "") for k in ("title", "slug", "eventSlug")).lower()
    if has_phrase(text, ESPORT_KEYWORDS):
        return ("电竞", True)
    if has_phrase(text, SPORT_KEYWORDS):
        league = league_from_position(trade)
        return (f"体育 / {league}", True)
    return ("其他", False)


def format_trade_message(wallet: str, meta: dict, trade: dict) -> str:
    kind, _ = trade_kind_label(trade)
    size = num(trade.get("size"))
    price = num(trade.get("price"))
    amount = size * price
    profit = max(0, size - amount)
    ts = int(num(trade.get("timestamp")))
    event_time = parse_time(trade.get("endDate") or trade.get("gameStartTime")) or position_ts(trade)
    event_slug = trade.get("eventSlug") or trade.get("slug")
    title = trade.get("title") or trade.get("slug") or "--"
    note = meta.get("note") or trade.get("name") or trade.get("pseudonym") or short(wallet)
    event_url = f"https://polymarket.com/event/{event_slug}" if event_slug else "https://polymarket.com"
    wallet_url = f"https://polymarket.com/profile/{wallet}"
    return "\n".join([
        "⏰【Polymarket 监控】⏰",
        f"**备注**：{note}",
        f"**地址**：[{short(wallet)}]({wallet_url})",
        f"**类型**：{kind}",
        f"**比赛**：{title}",
        f"**时间**：{datetime.fromtimestamp(event_time).strftime('%Y-%m-%d %H:%M') if event_time else '--'}",
        f"选项：[{trade.get('outcome') or '--'}]({event_url})",
        f"方向：{trade.get('side') or '--'}",
        "",
        f"金额：🎰 {fmt_usd(amount)}",
        f"价格：{price:.4f}",
        f"收益：🎰💰 {fmt_usd(profit)}",
        "",
        f"下注：{datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M') if ts else '--'}",
        "",
        f"Polymarket：[查看钱包个人资料]({event_url})",
    ])


def fmt_usd(value: float) -> str:
    return "US$" + f"{value:,.2f}" if abs(value) < 100 else "US$" + f"{value:,.0f}"


def trade_event_start_time(trade: dict) -> int | None:
    for key in ("gameStartTime", "startDate", "startTime", "eventStartTime", "start_date"):
        ts = parse_time(trade.get(key))
        if ts:
            return ts
    slug = trade.get("eventSlug") or trade.get("slug")
    if slug:
        ts = raw_event_start_by_slug(str(slug))
        if ts:
            return ts
        try:
            detail = fetch_event_by_slug(str(slug))
            event = detail.get("event") or {}
            ts = parse_time(event.get("gameStartTime") or event.get("startDate"))
            if ts:
                return ts
        except Exception:
            pass
    title = str(trade.get("title") or trade.get("market") or trade.get("question") or "").strip()
    ts = parse_scheduled_start(title, slug)
    if ts:
        return ts
    if title:
        ts = lookup_event_start_by_title(title)
        if ts:
            return ts
    return None


def event_year_from_slug(slug: str | None) -> int:
    match = re.search(r"(20\d{2})", str(slug or ""))
    return int(match.group(1)) if match else datetime.now().year


def parse_scheduled_start(text: str, slug: str | None = None) -> int | None:
    if not text:
        return None
    month_map = {
        "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
        "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
        "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
    }
    pattern = re.compile(
        r"(?:scheduled\s+for|starts?\s+at|start\s+time[:\s]+)?\b"
        r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
        r"aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"\s+(\d{1,2})(?:,\s*(20\d{2}))?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(AM|PM)\s*(ET|EST|EDT)\b",
        re.IGNORECASE,
    )
    match = pattern.search(text)
    if not match:
        return None
    month = month_map[match.group(1).lower()]
    day = int(match.group(2))
    year = int(match.group(3) or event_year_from_slug(slug))
    hour = int(match.group(4))
    minute = int(match.group(5) or 0)
    ampm = match.group(6).upper()
    if ampm == "PM" and hour != 12:
        hour += 12
    if ampm == "AM" and hour == 12:
        hour = 0
    dt = datetime(year, month, day, hour, minute, tzinfo=ZoneInfo("America/New_York"))
    return int(dt.timestamp())


def raw_event_start_by_slug(slug: str) -> int | None:
    def load() -> int | None:
        try:
            data = get_json_fast(api_url(GAMMA_API, "/events", {"slug": slug}), timeout=8)
        except Exception:
            return None
        event = data[0] if isinstance(data, list) and data else data if isinstance(data, dict) else None
        if not isinstance(event, dict):
            return None
        return event_object_start_time(event, slug)

    return cached(f"raw-event-start:{slug}", 3600, load)


def event_object_start_time(event: dict, slug: str | None = None) -> int | None:
    for key in ("description", "title", "ticker", "slug"):
        ts = parse_scheduled_start(str(event.get(key) or ""), slug or event.get("slug"))
        if ts:
            return ts
    for market in event.get("markets") or []:
        if isinstance(market, dict):
            for key in ("description", "question", "title", "slug"):
                ts = parse_scheduled_start(str(market.get(key) or ""), slug or event.get("slug") or market.get("slug"))
                if ts:
                    return ts
    ts = parse_time(event.get("gameStartTime") or event.get("startDate") or event.get("start_date"))
    if ts:
        return ts
    for market in event.get("markets") or []:
        if isinstance(market, dict):
            ts = parse_time(market.get("gameStartTime") or market.get("startDate") or market.get("start_date"))
            if ts:
                return ts
    return None


def lookup_event_start_by_title(title: str) -> int | None:
    key = "event-start:" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:120]

    def load() -> int | None:
        terms = [title]
        if " vs. " in title:
            teams = [part.strip() for part in title.split(" vs. ", 1)]
            terms.append(" ".join(teams))
        for term in terms:
            try:
                data = get_json_fast(api_url(GAMMA_API, "/events", {"q": term, "active": "true", "closed": "false", "limit": 10}), timeout=8)
            except Exception:
                continue
            rows = data if isinstance(data, list) else data.get("events", []) if isinstance(data, dict) else []
            needle = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
            for event in rows:
                if not isinstance(event, dict):
                    continue
                event_title = str(event.get("title") or event.get("slug") or "")
                haystack = re.sub(r"[^a-z0-9]+", " ", event_title.lower()).strip()
                if needle and needle not in haystack and haystack not in needle:
                    continue
                ts = event_object_start_time(event, event.get("slug"))
                if ts:
                    return ts
        return None

    return cached(key, 3600, load)


def format_trade_message(wallet: str, meta: dict, trade: dict) -> str:
    kind, _ = trade_kind_label(trade)
    size = num(trade.get("size"))
    price = num(trade.get("price"))
    amount = size * price
    profit = max(0, size - amount)
    ts = int(num(trade.get("timestamp")))
    event_time = trade_event_start_time(trade)
    event_slug = trade.get("eventSlug") or trade.get("slug")
    title = trade.get("title") or trade.get("slug") or "--"
    note = meta.get("note") or trade.get("name") or trade.get("pseudonym") or short(wallet)
    outcome = trade.get("outcome") or "--"
    event_url = f"https://polymarket.com/event/{event_slug}" if event_slug else "https://polymarket.com"
    wallet_url = f"https://polymarket.com/profile/{wallet}"
    event_time_text = datetime.fromtimestamp(event_time).strftime("%Y-%m-%d %H:%M") if event_time else "--"
    trade_time_text = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "--"
    status_text = "直播中" if event_time and int(time.time()) >= event_time else "赛前" if event_time else "--"
    return "\n".join([
        "<b>⏰【Polymarket 监控】⏰</b>",
        "",
        f"<b>备注</b>：{html.escape(str(note))}",
        f"<b>地址</b>：<code>{html.escape(str(wallet))}</code>",
        f"<b>类型</b>：{html.escape(str(kind))}",
        f"<b>比赛</b>：{html.escape(str(title))}",
        f"<b>时间</b>：{html.escape(event_time_text)}",
        f"<b>选项</b>：<a href=\"{html.escape(event_url)}\">{html.escape(str(outcome))}</a>",
        f"<b>方向</b>：{html.escape(str(trade.get('side') or '--'))}",
        f"<b>状态</b>：{status_text}",
        "",
        f"<b>金额</b>：🎰 {html.escape(fmt_usd(amount))}",
        f"<b>价格</b>：{price:.4f}",
        f"<b>收益</b>：💰 {html.escape(fmt_usd(profit))}",
        "",
        f"<b>下注</b>：{html.escape(trade_time_text)}",
        "<b>仅作投注分享，并非投注建议！</b>",
        "",
        f"Polymarket：<a href=\"{html.escape(wallet_url)}\">点击查看钱包Polymarket资料</a>",
    ])


def poll_tg_once() -> dict:
    payload = watchlist_payload()
    watch = payload.get("wallets") or {}
    notes = payload.get("notes") or {}
    sent = set(read_json_file(TG_SENT_PATH, []))
    new_sent = set(sent)
    pushed = 0
    scanned = 0
    for wallet, meta in list(watch.items())[:100]:
        wallet = str(wallet).lower()
        try:
            trades = get_json(api_url(DATA_API, "/trades", {"user": wallet, "limit": 20}), timeout=15)
            rows = trades if isinstance(trades, list) else trades.get("trades", []) if isinstance(trades, dict) else []
        except Exception:
            continue
        for trade in sorted(rows, key=lambda item: int(num(item.get("timestamp")))):
            kind, ok = trade_kind_label(trade)
            tx = str(trade.get("transactionHash") or trade.get("txHash") or "")
            key = f"{wallet}:{tx}:{trade.get('asset')}"
            if not ok or not tx or key in sent:
                continue
            amount = num(trade.get("size")) * num(trade.get("price"))
            if amount < 100:
                continue
            scanned += 1
            meta_obj = meta if isinstance(meta, dict) else {}
            meta_obj["note"] = notes.get(wallet) or meta_obj.get("note") or ""
            if send_telegram_message(format_trade_message(wallet, meta_obj, trade)):
                pushed += 1
                new_sent.add(key)
    write_json_file(TG_SENT_PATH, list(new_sent)[-5000:])
    return {"wallets": len(watch), "newTrades": scanned, "pushed": pushed}


def start_tg_monitor() -> None:
    global TG_MONITOR_STARTED
    if TG_MONITOR_STARTED:
        return
    TG_MONITOR_STARTED = True

    def run():
        while True:
            try:
                poll_tg_once()
            except Exception:
                pass
            time.sleep(45)

    threading.Thread(target=run, daemon=True).start()


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api(parsed)
            return
        if parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self.send_json({"error": "not found"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length).decode("utf-8") if length else "{}"
            payload = json.loads(body or "{}")
            if parsed.path == "/api/watchlist/backup":
                wallets = payload.get("wallets") if isinstance(payload, dict) else {}
                notes = payload.get("notes") if isinstance(payload, dict) else {}
                if not isinstance(wallets, dict):
                    wallets = {}
                if not isinstance(notes, dict):
                    notes = {}
                out = {"updatedAt": int(time.time()), "wallets": wallets, "notes": notes}
                write_json_file(WATCHLIST_PATH, out)
                self.send_json({"ok": True, "path": str(WATCHLIST_PATH), "count": len(wallets)})
            else:
                self.send_json({"error": "not found"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def send_json(self, payload: Any, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_api(self, parsed):
        try:
            query = urllib.parse.parse_qs(parsed.query)
            one = lambda key, default="": (query.get(key) or [default])[0]
            if parsed.path == "/api/events":
                self.send_json(fetch_events(one("kind", "sports"), one("status", "active"), one("q", ""), sport=one("sport", "all")))
            elif parsed.path == "/api/event":
                self.send_json(fetch_event_by_slug(one("slug")))
            elif parsed.path == "/api/feed":
                self.send_json(event_feed(one("slug")))
            elif parsed.path == "/api/chart":
                self.send_json(event_chart(one("slug")))
            elif parsed.path == "/api/wallet":
                since = parse_time(one("since")) or DEFAULT_SINCE_TS
                self.send_json(wallet_profile(one("address"), since_ts=since, period=one("period", "month")))
            elif parsed.path == "/api/wallets":
                since = parse_time(one("since")) or DEFAULT_SINCE_TS
                raw_page = one("page", "1")
                raw_page_size = one("pageSize", "10")
                page = int(raw_page) if raw_page.isdigit() else 1
                page_size = int(raw_page_size) if raw_page_size.isdigit() else 10
                self.send_json(wallets_data(
                    one("sort", "pnl"),
                    page=page,
                    page_size=page_size,
                    since_ts=since,
                    period=one("period", "month"),
                ))
            elif parsed.path == "/api/refresh":
                CACHE.clear()
                self.send_json({"ok": True})
            elif parsed.path == "/api/sports":
                self.send_json({"sports": get_sports_tags()})
            elif parsed.path == "/api/leagues":
                self.send_json(leagues_data())
            elif parsed.path == "/api/db/status":
                self.send_json(db_status())
            elif parsed.path == "/api/db/sync-wallets":
                since = parse_time(one("since")) or DEFAULT_SINCE_TS
                raw_limit = one("limit", "40")
                limit = int(raw_limit) if raw_limit.isdigit() else 40
                self.send_json(sync_wallet_database(one("period", "month"), limit=limit, since_ts=since))
            elif parsed.path == "/api/db/refresh-wallets":
                since = parse_time(one("since")) or DEFAULT_SINCE_TS
                raw_limit = one("limit", "20")
                limit = int(raw_limit) if raw_limit.isdigit() else 20
                self.send_json(refresh_wallets_background(one("period", "month"), limit=limit, since_ts=since))
            elif parsed.path == "/api/db/refresh-status":
                self.send_json(refresh_job_status())
            elif parsed.path == "/api/watchlist/backup":
                self.send_json(watchlist_payload())
            elif parsed.path == "/api/tg/status":
                self.send_json(tg_status())
            elif parsed.path == "/api/tg/poll":
                self.send_json(poll_tg_once())
            else:
                self.send_json({"error": "not found"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8791"))
    os.chdir(ROOT)
    start_tg_monitor()
    print("Polymarket Wallet Lens starting...")
    print(f"  PORT: {port}")
    print(f"  Gamma: {GAMMA_API}")
    print(f"  Data:  {DATA_API}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
