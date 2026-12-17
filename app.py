# -*- coding: utf-8 -*-
"""Обучающий курс Python / SQL / AI: сайт + прогресс.

Служба на 127.0.0.1:8023, снаружи через nginx по /learn/.
Статика (index.html, app.js, content.json) лежит рядом в ./web.
Прогресс — SQLite /var/lib/learn/learn.db: отметки тем, лучшие результаты тестов,
практика. Доступ по ключу ?k=... (сравнивается с LEARN_KEY).
"""
import os
import sqlite3
import time

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
FILES = "/var/www/site/learn"          # старые PDF и CSV
DB = "/var/lib/learn/learn.db"
KEY = ""


def load_key():
    global KEY
    p = "/etc/learn/env"
    try:
        for line in open(p, encoding="utf-8"):
            if line.startswith("LEARN_KEY="):
                KEY = line.split("=", 1)[1].strip().strip('"')
    except FileNotFoundError:
        pass


load_key()
os.makedirs(os.path.dirname(DB), exist_ok=True)

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def db():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS topics(
        key TEXT NOT NULL, topic TEXT NOT NULL,
        done INTEGER NOT NULL DEFAULT 0,
        score INTEGER NOT NULL DEFAULT 0,
        total INTEGER NOT NULL DEFAULT 0,
        practice INTEGER NOT NULL DEFAULT 0,
        updated TEXT NOT NULL,
        PRIMARY KEY (key, topic));
    CREATE TABLE IF NOT EXISTS tasks(
        key TEXT NOT NULL, task_id TEXT NOT NULL,
        done INTEGER NOT NULL DEFAULT 0,
        updated TEXT NOT NULL,
        PRIMARY KEY (key, task_id));
    CREATE TABLE IF NOT EXISTS weeks(
        key TEXT NOT NULL, week INTEGER NOT NULL,
        score INTEGER NOT NULL DEFAULT 0,
        total INTEGER NOT NULL DEFAULT 0,
        practice INTEGER NOT NULL DEFAULT 0,
        updated TEXT NOT NULL,
        PRIMARY KEY (key, week));
    """)
    return con


def check(key: str):
    if not KEY or key != KEY:
        raise HTTPException(status_code=404)


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def state(con):
    topics = {r["topic"]: {"done": bool(r["done"]), "score": r["score"],
                           "total": r["total"], "practice": bool(r["practice"]),
                           "updated": r["updated"]}
              for r in con.execute("SELECT * FROM topics WHERE key=?", (KEY,))}
    weeks = {str(r["week"]): {"score": r["score"], "total": r["total"],
                              "practice": bool(r["practice"]), "updated": r["updated"]}
             for r in con.execute("SELECT * FROM weeks WHERE key=?", (KEY,))}
    tasks = {r["task_id"]: bool(r["done"])
             for r in con.execute("SELECT * FROM tasks WHERE key=?", (KEY,))}
    return {"topics": topics, "weeks": weeks, "tasks": tasks}


@app.get("/api/state")
def api_state(request: Request):
    check(request.query_params.get("k", ""))
    con = db()
    data = state(con)
    con.close()
    return JSONResponse(data)


@app.post("/api/topic")
async def api_topic(request: Request):
    check(request.query_params.get("k", ""))
    b = await request.json()
    tid = str(b.get("topic") or "")[:32]
    if not tid:
        raise HTTPException(status_code=400, detail="нет темы")
    con = db()
    cur = con.execute("SELECT * FROM topics WHERE key=? AND topic=?", (KEY, tid)).fetchone()
    done = cur["done"] if cur else 0
    score = cur["score"] if cur else 0
    total = cur["total"] if cur else 0
    practice = cur["practice"] if cur else 0
    if "done" in b:
        done = 1 if b["done"] else 0
    if "score" in b:
        s, t = int(b.get("score") or 0), int(b.get("total") or 0)
        if t > 0 and (score == 0 or s >= score):
            score, total = max(0, min(s, t)), t
    if "practice" in b:
        practice = 1 if b["practice"] else 0
    con.execute("INSERT INTO topics(key, topic, done, score, total, practice, updated) "
                "VALUES (?,?,?,?,?,?,?) ON CONFLICT(key, topic) DO UPDATE SET "
                "done=excluded.done, score=excluded.score, total=excluded.total, "
                "practice=excluded.practice, updated=excluded.updated",
                (KEY, tid, done, score, total, practice, now()))
    con.commit()
    data = state(con)
    con.close()
    return JSONResponse({"ok": True, **data})


@app.post("/api/task")
async def api_task(request: Request):
    check(request.query_params.get("k", ""))
    b = await request.json()
    tid = str(b.get("task_id") or "")[:48]
    if not tid:
        raise HTTPException(status_code=400, detail="нет задания")
    done = 1 if b.get("done", True) else 0
    con = db()
    con.execute("INSERT INTO tasks(key, task_id, done, updated) VALUES (?,?,?,?) "
                "ON CONFLICT(key, task_id) DO UPDATE SET done=excluded.done, updated=excluded.updated",
                (KEY, tid, done, now()))
    con.commit()
    data = state(con)
    con.close()
    return JSONResponse({"ok": True, **data})


@app.post("/api/week")
async def api_week(request: Request):
    check(request.query_params.get("k", ""))
    b = await request.json()
    week = int(b.get("week") or 0)
    if not week:
        raise HTTPException(status_code=400, detail="нет недели")
    con = db()
    cur = con.execute("SELECT * FROM weeks WHERE key=? AND week=?", (KEY, week)).fetchone()
    score = cur["score"] if cur else 0
    total = cur["total"] if cur else 0
    practice = cur["practice"] if cur else 0
    if "score" in b:
        s, t = int(b.get("score") or 0), int(b.get("total") or 0)
        if t > 0 and (score == 0 or s >= score):
            score, total = max(0, min(s, t)), t
    if "practice" in b:
        practice = 1 if b["practice"] else 0
    con.execute("INSERT INTO weeks(key, week, score, total, practice, updated) "
                "VALUES (?,?,?,?,?,?) ON CONFLICT(key, week) DO UPDATE SET "
                "score=excluded.score, total=excluded.total, "
                "practice=excluded.practice, updated=excluded.updated",
                (KEY, week, score, total, practice, now()))
    con.commit()
    data = state(con)
    con.close()
    return JSONResponse({"ok": True, **data})


@app.get("/files/{name}")
def file_get(name: str):
    if "/" in name or ".." in name:
        raise HTTPException(status_code=404)
    p = os.path.join(FILES, name)
    if not os.path.exists(p):
        raise HTTPException(status_code=404)
    return FileResponse(p)


@app.get("/")
def index():
    return FileResponse(os.path.join(WEB, "index.html"), headers={"Cache-Control": "no-cache"})


app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
