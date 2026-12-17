# -*- coding: utf-8 -*-
"""Собирает web/content.json из content_1.py, content_2.py и content_extra.py."""
import copy
import json
import os
import random

import content_1
import content_2
import content_extra as ex
import content_theory as th

WEEKS = content_1.WEEKS + content_2.WEEKS

errors = []
for w in WEEKS:
    if len(w["topics"]) != 3:
        errors.append("неделя %s: тем не 3" % w["n"])
    for t in w["topics"]:
        extra = ex.EXTRA_QUIZ.get(t["id"], [])
        if len(extra) != 2:
            errors.append(t["id"] + ": нет 2 доп. вопросов")
        t["quiz"] = t["quiz"] + extra          # банк 6 вопросов, тест берёт 4 случайных
        t["dyn"] = ex.DYN.get(t["id"], [])
        add = th.THEORY_ADD.get(t["id"])
        if not add:
            errors.append(t["id"] + ": нет расширенной теории")
        else:
            t["theory"] = add.get("intro", []) + t["theory"] + add.get("more", [])
        if not t.get("theory"):
            errors.append(t["id"] + ": нет теории")
        for q in t["quiz"]:
            if len(q["o"]) != 4 or not (0 <= q["a"] < 4) or not q.get("e"):
                errors.append("%s: плохой вопрос %r" % (t["id"], q["q"][:30]))
        p = t.get("practice") or {}
        if p.get("mode") != "open" and not p.get("answers"):
            errors.append(t["id"] + ": практика без ответа")

for wk, tasks in ex.WEEK_TASKS.items():
    if len(tasks) < 3:
        errors.append("неделя %s: заданий меньше 3" % wk)
    for i, task in enumerate(tasks):
        if task["kind"] == "code":
            if not task.get("func") or not task.get("tests"):
                errors.append("неделя %s задача %s: у кода нет тестов" % (wk, i))
        elif task["kind"] == "input":
            if not task.get("answers"):
                errors.append("неделя %s задача %s: input без ответа" % (wk, i))

if errors:
    print("ОШИБКИ:")
    for e in errors:
        print("  -", e)
    raise SystemExit(1)

rnd = random.Random(2026)
week_tests = {}
for w in WEEKS:
    bank = []
    for t in w["topics"]:
        bank += [copy.deepcopy(q) for q in t["quiz"]]
    for q in bank:
        correct = q["o"][q["a"]]
        rnd.shuffle(q["o"])
        q["a"] = q["o"].index(correct)
    week_tests[str(w["n"])] = {
        "bank": bank,
        "pick": 8,
        "dyn": sum([t.get("dyn", []) for t in w["topics"]], [])[:3],
        "tasks": ex.WEEK_TASKS[w["n"]],
    }

for w in WEEKS:
    for t in w["topics"]:
        for q in t["quiz"]:
            correct = q["o"][q["a"]]
            rnd.shuffle(q["o"])
            q["a"] = q["o"].index(correct)

os.makedirs("web", exist_ok=True)
json.dump({"weeks": WEEKS, "weekTests": week_tests},
          open("web/content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n_topics = sum(len(w["topics"]) for w in WEEKS)
n_q = sum(len(t["quiz"]) for w in WEEKS for t in w["topics"])
n_tasks = sum(len(v) for v in ex.WEEK_TASKS.values())
print("недель: %d, тем: %d, банк вопросов: %d, заданий недель: %d, размер: %d КБ" % (
    len(WEEKS), n_topics, n_q, n_tasks, os.path.getsize("web/content.json") // 1024))
