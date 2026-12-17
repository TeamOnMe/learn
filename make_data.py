# -*- coding: utf-8 -*-
"""Данные для практики pandas: 48 отгрузок подлокотников за 2026 год + план по регионам.

Пишет data/otgruzki.csv, data/plan.csv и data/answers.json (эталонные числа для самопроверки).
"""
import csv, json, os, random
from collections import defaultdict

random.seed(20261213)
os.makedirs("data", exist_ok=True)

clients = ["Мебель-Стиль", "Диван-Плюс", "Кухни Поволжья", "Уют-Дом", "Офис-Мебель", "Софа-Град"]
regions = ["Москва", "Санкт-Петербург", "Нижний Новгород", "Екатеринбург", "Новосибирск"]
products = ["Базис", "Стандарт", "Комфорт", "Эрго", "Премиум"]
managers = ["Иванов", "Петрова", "Смирнов"]
prices = {"Базис": 450, "Стандарт": 620, "Комфорт": 780, "Эрго": 950, "Премиум": 1250}

rows = []
month_days = [15, 18, 22, 27]
for m in range(1, 13):
    for k in range(4):
        day = month_days[k]
        client = random.choice(clients)
        region = random.choice(regions)
        product = random.choice(products)
        qty = random.randint(20, 180)
        price = prices[product]
        discount = random.choice([0, 0, 0, 5, 5, 7, 10])
        paid = "да" if random.random() < 0.8 else "нет"
        rows.append({
            "дата": "2026-%02d-%02d" % (m, day),
            "заказ": "P-%d%02d" % (m, k + 1),
            "клиент": client,
            "регион": region,
            "продукт": product,
            "кол-во": qty,
            "цена_руб": price,
            "скидка_%": discount,
            "оплачено": paid,
            "менеджер": random.choice(managers),
        })

with open("data/otgruzki.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

plan = {"Москва": 900000, "Санкт-Петербург": 620000, "Нижний Новгород": 500000,
        "Екатеринбург": 430000, "Новосибирск": 380000}
with open("data/plan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["регион", "план_выручки"])
    for r, v in plan.items():
        w.writerow([r, v])


def rev(r):
    return r["кол-во"] * r["цена_руб"] * (1 - r["скидка_%"] / 100)


answers = {}
answers["rows"] = len(rows)
answers["qty_sum"] = sum(r["кол-во"] for r in rows)
sep = [r for r in rows if r["дата"].startswith("2026-09")]
answers["sep_rows"] = len(sep)
answers["sep_rev"] = round(sum(rev(r) for r in sep))
by_prod = defaultdict(float)
by_client = defaultdict(float)
by_month = defaultdict(float)
by_region = defaultdict(float)
for r in rows:
    by_prod[r["продукт"]] += rev(r)
    by_client[r["клиент"]] += rev(r)
    by_month[r["дата"][:7]] += rev(r)
    by_region[r["регион"]] += rev(r)
answers["by_product"] = {k: round(v) for k, v in sorted(by_prod.items(), key=lambda x: -x[1])}
answers["top_clients"] = [[k, round(v)] for k, v in sorted(by_client.items(), key=lambda x: -x[1])[:3]]
answers["best_month"] = max(by_month.items(), key=lambda x: x[1])[0]
answers["best_month_rev"] = round(max(by_month.values()))
answers["avg_check"] = round(sum(rev(r) for r in rows) / len(rows))
unpaid = [r for r in rows if r["оплачено"] == "нет"]
answers["unpaid_share"] = round(sum(rev(r) for r in unpaid) / sum(rev(r) for r in rows) * 100, 1)
answers["discount_over5_rows"] = len([r for r in rows if r["скидка_%"] > 5])
answers["discount_over5_rev"] = round(sum(rev(r) for r in rows if r["скидка_%"] > 5))
answers["premium_clients"] = len({r["клиент"] for r in rows if r["продукт"] == "Премиум"})
pf = []
for reg, pl in plan.items():
    fact = by_region.get(reg, 0)
    pf.append([reg, round(fact), pl, round(fact / pl * 100)])
answers["plan_fact"] = pf
json.dump(answers, open("data/answers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(answers, ensure_ascii=False, indent=1))

with open("data/otgruzki_preview.csv", "w", encoding="utf-8") as f:
    f.write("\n".join(",".join(str(v) for v in r.values()) for r in rows[:8]))
print("строк:", len(rows))
