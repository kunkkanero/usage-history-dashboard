import json
import webbrowser
from datetime import date, timedelta
from pathlib import Path
from threading import Timer

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


APP_DIR = Path(__file__).parent
STATIC_DIR = APP_DIR / "static"
CONFIG_PATH = APP_DIR / "workspace.json"


class Workspace(BaseModel):
    manictime_daily: str = ""
    manictime_monthly: str = ""
    qq_summary: str = ""
    wechat_summary: str = ""
    ditto_summary: str = ""
    summary: str = ""
    reports_dir: str = ""


def load_workspace():
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return Workspace().model_dump()


def load_json_file(path):
    if not path:
        return {}
    file_path = Path(path)
    if not file_path.exists():
        return {}
    try:
        return json.loads(file_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}


def safe_date(value):
    try:
        return date.fromisoformat(value[:10])
    except (ValueError, TypeError):
        return None


def expand_range(start, end):
    if not start or not end:
        return []
    try:
        current = date.fromisoformat(start[:10])
        final = date.fromisoformat(end[:10])
    except ValueError:
        return []
    if final < current or (final - current).days > 800:
        return []
    return [(current + timedelta(days=i)).isoformat() for i in range((final - current).days + 1)]


def timeline_rows(manictime, qq, wechat, ditto, start, end):
    days = expand_range(start, end)
    rows = []
    for day in days:
        m = manictime.get(day, {})
        q = qq.get("daily", {}).get(day, {})
        w = wechat.get("daily", {}).get(day, {})
        d = ditto.get("daily", {}).get(day, {})
        rows.append({
            "date": day,
            "activity_hours": round(float(m.get("hours", 0) or 0), 2),
            "categories": m.get("categories", {}),
            "top_processes": m.get("top_processes", [])[:6],
            "qq_self": int(q.get("self", 0) or 0),
            "qq_messages": int(q.get("messages", 0) or 0),
            "wechat_self": int(w.get("self", 0) or 0),
            "wechat_messages": int(w.get("messages", 0) or 0),
            "ditto_clips": int(d.get("count", 0) or 0),
        })
    return rows


def aggregate(rows):
    total = round(sum(row["activity_hours"] for row in rows), 2)
    categories = {}
    for row in rows:
        for name, hours in row["categories"].items():
            categories[name] = round(categories.get(name, 0) + float(hours or 0), 2)
    active = sum(row["activity_hours"] > 0.05 for row in rows)
    return {
        "days": len(rows),
        "active_days": active,
        "activity_hours": total,
        "categories": sorted(categories.items(), key=lambda item: item[1], reverse=True),
        "qq_self": sum(row["qq_self"] for row in rows),
        "wechat_self": sum(row["wechat_self"] for row in rows),
        "ditto_clips": sum(row["ditto_clips"] for row in rows),
    }


app = FastAPI(title="Usage History Dashboard", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/workspace")
def get_workspace():
    return load_workspace()


@app.post("/api/workspace")
def save_workspace(config: Workspace):
    CONFIG_PATH.write_text(config.model_dump_json(indent=2), encoding="utf-8")
    return {"ok": True}


@app.get("/api/dashboard")
def dashboard(start: str = Query(""), end: str = Query("")):
    config = load_workspace()
    manictime = load_json_file(config.get("manictime_daily"))
    qq = load_json_file(config.get("qq_summary"))
    wechat = load_json_file(config.get("wechat_summary"))
    ditto = load_json_file(config.get("ditto_summary"))

    dates = sorted(key for key in manictime if safe_date(key))
    start = start or (dates[0] if dates else "")
    end = end or (dates[-1] if dates else "")
    rows = timeline_rows(manictime, qq, wechat, ditto, start, end)
    return JSONResponse({
        "start": start,
        "end": end,
        "coverage": dates[:1] + dates[-1:] if dates else [],
        "aggregate": aggregate(rows),
        "rows": rows,
        "sources": {
            "manictime_daily": bool(config.get("manictime_daily")),
            "qq_summary": bool(config.get("qq_summary")),
            "wechat_summary": bool(config.get("wechat_summary")),
            "ditto_summary": bool(config.get("ditto_summary")),
        },
    })


@app.get("/api/report")
def report():
    config = load_workspace()
    reports_dir = Path(config.get("reports_dir") or "")
    if not reports_dir.exists():
        return {"reports": []}
    files = sorted(reports_dir.glob("*.md"), key=lambda path: path.stat().st_mtime, reverse=True)
    result = []
    for path in files[:50]:
        result.append({"name": path.name, "size": path.stat().st_size, "mtime": path.stat().st_mtime})
    return {"reports": result}


@app.get("/api/report/content")
def report_content(name: str):
    config = load_workspace()
    reports_dir = Path(config.get("reports_dir") or "")
    path = reports_dir / Path(name).name
    if not path.exists():
        raise HTTPException(404, "Report not found")
    return FileResponse(path)

