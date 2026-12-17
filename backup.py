#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Резервная копия прогресса обучения: /root/backups/learn/learn-ГГГГ-ММ-ДД.db, хранить 30 дней."""
import os, sqlite3, time

SRC = "/var/lib/learn/learn.db"
DST_DIR = "/root/backups/learn"

os.makedirs(DST_DIR, exist_ok=True)
dst = os.path.join(DST_DIR, "learn-%s.db" % time.strftime("%Y-%m-%d"))
tmp = dst + ".tmp"
src = sqlite3.connect("file:%s?mode=ro" % SRC, uri=True)
out = sqlite3.connect(tmp)
src.backup(out)
out.close()
src.close()
os.replace(tmp, dst)
now = time.time()
for f in os.listdir(DST_DIR):
    p = os.path.join(DST_DIR, f)
    if f.endswith(".db") and now - os.path.getmtime(p) > 30 * 86400:
        os.remove(p)
print("backup", dst, os.path.getsize(dst))
