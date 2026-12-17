# -*- coding: utf-8 -*-
"""Два документа: «Задания_pandas.docx» и «Разбор_pandas.docx»."""
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

WINE = RGBColor(0x57, 0x14, 0x22)
GREY = RGBColor(0x6B, 0x6B, 0x6B)
DARK = RGBColor(0x1F, 0x1F, 0x1F)
CREAM = "F4EFE5"
ANS = json.load(open("/root/projects/learn/data/answers.json", encoding="utf-8"))


def new_doc():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.7)
    s.top_margin = s.bottom_margin = Cm(1.5)
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(10.5)
    st.font.color.rgb = DARK
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.line_spacing = 1.12
    return doc


def shade(par, color):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    pPr.append(shd)


def title(doc, t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(20)
    r.bold = True
    r.font.color.rgb = WINE
    p.paragraph_format.space_after = Pt(2)


def sub(doc, t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(10)
    r.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(10)


def h1(doc, t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t)
    r.bold = True
    r.font.size = Pt(12.5)
    r.font.color.rgb = WINE


def box(doc, t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.right_indent = Cm(0.3)
    shade(p, CREAM)
    r = p.add_run(t)
    r.font.size = Pt(10)


def mono(doc, t, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_together = True
    p.paragraph_format.left_indent = Cm(0.4)
    r = p.add_run(t)
    r.font.name = "Consolas"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    r.font.size = Pt(9.5)
    if color:
        r.font.color.rgb = color


def para(doc, t, bold_lead=None, size=10.5, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    if bold_lead:
        rb = p.add_run(bold_lead)
        rb.bold = True
        rb.font.size = Pt(size)
        rb.font.color.rgb = WINE
    r = p.add_run(t)
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return p


def table(doc, headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = WINE
        tcPr = c._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), CREAM)
        tcPr.append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].width = Cm(widths[i])
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(9.2)
    return t


# ============ ЗАДАНИЯ ============
doc = new_doc()
title(doc, "pandas: 10 задач на отгрузках")
sub(doc, "Практика к неделям 2–3  ·  файл data/otgruzki.csv (48 строк)  ·  ответы — числами")

box(doc, "Как работать. Запусти Python там, где удобно (я могу запускать твой код прямо в чате — просто "
         "пришли его). Читай файл через pandas.read_csv. Каждую задачу решай сначала словами: «беру столбцы…, "
         "фильтрую…, группирую…», потом кодом. В конце сверь числа с файлом «Разбор_pandas.docx».")

h1(doc, "Данные: что в файле")
para(doc, "otgruzki.csv — 48 отгрузок подлокотников за 2026 год, по 4 в месяц. Колонки:")
mono(doc, "дата       2026-01-15        (строка, формат ГГГГ-ММ-ДД)\n"
          "заказ      P-101             (номер)\n"
          "клиент     Мебель-Стиль      (6 компаний)\n"
          "регион     Москва            (5 регионов)\n"
          "продукт    Базис…Премиум     (5 моделей)\n"
          "кол-во     120               (штук)\n"
          "цена_руб   780               (₽ за штуку)\n"
          "скидка_%   5                 (0, 5, 7 или 10)\n"
          "оплачено   да / нет\n"
          "менеджер   Иванов / Петрова / Смирнов")
para(doc, "Важно: выручка в файле не посчитана — её нужно получить как "
          "кол-во × цена_руб × (1 − скидка_% / 100). Это первое, что делает аналитик: считает метрику.")
para(doc, "plan.csv — план выручки по регионам (2 колонки: регион, план_выручки), 5 строк.")

h1(doc, "Задачи")
tasks = [
    ("1. Разведка", "Сколько строк в файле и сколько всего штук отгружено (сумма кол-ва)?",
     "Шаг 1 — всегда разведка: размер, типы, пропуски. В pandas: df.shape, df[\"кол-во\"].sum()."),
    ("2. Сентябрь", "Сколько отгрузок было в сентябре 2026 и какая по ним выручка?",
     "Отбор по дате и сумма новой колонки. Проверь, что дата — строковый столбец, а не число."),
    ("3. По продуктам", "Выручка по каждому продукту, от большего к меньшему. С каким продуктом заработали больше всего?",
     "groupby по продукту и sum по колонке выручки; потом sort_values."),
    ("4. Топ клиентов", "Три клиента с максимальной выручкой — названия и суммы.",
     "Сгруппируй по клиенту, отсортируй, возьми head(3)."),
    ("5. Неоплаченное", "Какую долю выручки (в процентах) составляют неоплаченные отгрузки (оплачено = «нет»)?",
     "Две суммы: все и только неоплаченные; подели и умножь на 100."),
    ("6. Лучший месяц", "Какой месяц 2026 года принёс больше всего выручки и сколько?",
     "Достань из даты «ГГГГ-ММ» — это можно сделать через .str[:7] или to_datetime."),
    ("7. Средний чек", "Какая средняя выручка одной отгрузки по всем 48 строкам?",
     "Среднее по колонке выручки — mean(). Не среднее арифметическое по продуктам."),
    ("8. Скидки", "Сколько отгрузок со скидкой больше 5% и на какую сумму?",
     "Фильтр по колонке скидка_%, затем len() и sum()."),
    ("9. Премиум", "Сколько разных клиентов покупали продукт «Премиум»?",
     "Отфильтруй строки, возьми столбец клиент и посчитай уникальные: nunique() или set()."),
    ("10. План/факт", "Присоедини план (plan.csv) и посчитай выполнение по регионам в процентах. "
     "Какие регионы не выполнили план?", "merge по региону, факт / план × 100. Проверь, нет ли регионов без плана."),
]
for name, text, hint in tasks:
    p = para(doc, text, bold_lead=name + ". ")
    p.paragraph_format.space_before = Pt(6)
    para(doc, "Подсказка: " + hint, size=9.5, color=GREY)

h1(doc, "Что сдать")
para(doc, "Одно число или список чисел на каждую задачу — можно просто строкой в чат. Код пришли, если "
          "хочешь, чтобы я его проверил и показал оптимальный вариант. Не обязательно решать за один раз: "
          "по 3 задачи в день нормально.")

doc.save("/root/projects/learn/Задания_pandas.docx")

# ============ РАЗБОР ============
doc = new_doc()
title(doc, "pandas: разбор 10 задач")
sub(doc, "Сверяй после того, как решил сам. Код — один из вариантов, не единственный правильный.")

h1(doc, "Подготовка")
mono(doc, "import pandas as pd\n"
          "df = pd.read_csv(\"data/otgruzki.csv\")\n"
          "df[\"выручка\"] = df[\"кол-во\"] * df[\"цена_руб\"] * (1 - df[\"скидка_%\"] / 100)")

h1(doc, "Ответы и решения")
rows = [
    ("1. Разведка", f"{ANS['rows']} строк, {ANS['qty_sum']} шт.", "len(df), df[\"кол-во\"].sum()"),
    ("2. Сентябрь", f"{ANS['sep_rows']} отгрузки, {ANS['sep_rev']:,} ₽".replace(",", " "),
     "df[df[\"дата\"].str.startswith(\"2026-09\")]"),
    ("3. По продуктам", "Премиум {} ₽, Базис {} ₽, Стандарт {} ₽, Эрго {} ₽, Комфорт {} ₽".format(
        *["{:,}".format(v).replace(",", " ") for v in ANS["by_product"].values()]),
     "df.groupby(\"продукт\")[\"выручка\"].sum().sort_values(ascending=False)"),
    ("4. Топ клиентов", "; ".join(f"{c} — {v:,} ₽".replace(",", " ")
                                   for c, v in ANS["top_clients"]),
     "df.groupby(\"клиент\")[\"выручка\"].sum().nlargest(3)"),
    ("5. Неоплаченное", f"{ANS['unpaid_share']} %", "df[df[\"оплачено\"]==\"нет\"][\"выручка\"].sum() / df[\"выручка\"].sum() * 100"),
    ("6. Лучший месяц", f"{ANS['best_month']} — {ANS['best_month_rev']:,} ₽".replace(",", " "),
     "df.groupby(df[\"дата\"].str[:7])[\"выручка\"].sum().idxmax()"),
    ("7. Средний чек", f"{ANS['avg_check']:,} ₽".replace(",", " "), "df[\"выручка\"].mean()"),
    ("8. Скидки", f"{ANS['discount_over5_rows']} отгрузок, {ANS['discount_over5_rev']:,} ₽".replace(",", " "),
     "df[df[\"скидка_%\"] > 5]"),
    ("9. Премиум", f"{ANS['premium_clients']} клиента", "df[df[\"продукт\"]==\"Премиум\"][\"клиент\"].nunique()"),
]
for name, ans, code in rows:
    para(doc, ans, bold_lead=name + ". ")
    mono(doc, code)

para(doc, "10. План/факт.", bold_lead="", ) if False else None
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(6)
r = p.add_run("10. План/факт. ")
r.bold = True
r.font.size = Pt(10.5)
r.font.color.rgb = WINE
r2 = p.add_run("Ниже факт, план и процент выполнения. План не выполнил Санкт-Петербург (95 %), "
               "остальные регионы выше плана.")
r2.font.size = Pt(10.5)
mono(doc, "plan = pd.read_csv(\"data/plan.csv\")\n"
          "fact = df.groupby(\"регион\")[\"выручка\"].sum().reset_index(name=\"факт\")\n"
          "m = fact.merge(plan, on=\"регион\")\n"
          "m[\"выполнение_%\"] = (m[\"факт\"] / m[\"план_выручки\"] * 100).round(0)")
table(doc, ["Регион", "Факт, ₽", "План, ₽", "Выполнение, %"],
      [[r[0], f"{r[1]:,}".replace(",", " "), f"{r[2]:,}".replace(",", " "), r[3]] for r in ANS["plan_fact"]],
      [5.0, 4.2, 4.2, 4.0])

h1(doc, "Три частые ошибки")
para(doc, "Считать выручку как кол-во × цену и забыть скидку — числа разойдутся на 5–10 %.")
para(doc, "Считать средний чек как среднее по средним (по продуктам) вместо среднего по всем отгрузкам.")
para(doc, "Путать количество строк и количество уникальных клиентов: 48 строк — это не 48 клиентов.")

doc.save("/root/projects/learn/Разбор_pandas.docx")
print("ok")
