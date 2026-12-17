# -*- coding: utf-8 -*-
"""План обучения Python + SQL + AI на 8 недель -> docx (A4)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

WINE = RGBColor(0x57, 0x14, 0x22)
GREY = RGBColor(0x6B, 0x6B, 0x6B)
DARK = RGBColor(0x1F, 0x1F, 0x1F)
CREAM = "F4EFE5"

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(1.6)
s.top_margin = Cm(1.4)
s.bottom_margin = Cm(1.4)

st = doc.styles["Normal"]
st.font.name = "Arial"
st.font.size = Pt(10.5)
st.font.color.rgb = DARK
st._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(0)
st.paragraph_format.line_spacing = 1.1


def shade(par, color):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    pPr.append(shd)


def cell_shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def title(t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(21)
    r.bold = True
    r.font.color.rgb = WINE
    p.paragraph_format.space_after = Pt(2)


def sub(t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(10)
    r.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(10)


def h1(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = WINE


def box(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.right_indent = Cm(0.3)
    shade(p, CREAM)
    r = p.add_run(t)
    r.font.size = Pt(10)


def bullet(t):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.first_line_indent = Cm(-0.6)
    pf.space_after = Pt(3.5)
    r = p.add_run("—  ")
    r.font.color.rgb = WINE
    r.bold = True
    r2 = p.add_run(t)
    r2.font.size = Pt(10.5)


def step(lead, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(3)
    pf.left_indent = Cm(0.25)
    r = p.add_run(lead + "  ")
    r.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = WINE
    r2 = p.add_run(text)
    r2.font.size = Pt(10.5)


def small(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.25)
    r = p.add_run(text)
    r.font.size = Pt(9.5)
    r.font.color.rgb = GREY


def table(headers, rows, widths, sizes=(9, 9.5)):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    hdr = t.rows[0]
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = WINE
        cell_shade(c, CREAM)
    hdr._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].width = Cm(widths[i])
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.size = Pt(sizes[1])
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return t


title("Обучение Python, SQL и AI")
sub("Тимофей  ·  8 недель  ·  3 занятия в неделю по 40–50 минут  ·  теория и практика на равных")

box("Как устроено. Каждая неделя — три коротких шага: 20 минут теории и 30–40 минут практики. "
    "Теория — по ссылкам на бесплатные курсы Stepik и коротким конспектам. Практика — на твоих "
    "же тренажёрах на сайте: /sql/ (12 SQL-задач), /functions/ (12 задач по Python), /sber/ "
    "(квиз из 100 вопросов) — и на новых задачах из файла данных. В конце недели присылаешь мне "
    "в чат одну строку: «неделя 3: сделано, застрял на задаче 7». Я проверяю и разбираю ошибки.")

box("Правило темпа. Лучше 30 минут каждый день, чем три часа в субботу. Пропустил день — не "
    "догоняй всё скопом, просто продолжай со следующего шага. Важнее не пройти курс, а научиться "
    "писать код руками и объяснять словами, почему он такой.")

h1("Что у тебя уже есть")
bullet("/sql/ — 12 SQL-задач с автопроверкой: SELECT, WHERE, GROUP BY, JOIN, HAVING. Идёт как практика 4-й и 5-й недель.")
bullet("/functions/ — 12 задач на функции Python: база для 1-й недели.")
bullet("/sber/ — квиз на 100 вопросов по банковским продуктам, аналитике, SQL, Python и AI. Пригодится на 6-й и 8-й неделях.")
bullet("Данные для недель 2–3 — файл otgruzki.csv в папке data: 48 отгрузок подлокотников за 2026 год, с продуктами, регионами, скидками и признаком оплаты.")

h1("Расписание недель")
table(
    ["Неделя", "Тема", "Что сдать в чат"],
    [
        ["1", "Python: списки, словари, множества, функции", "Номера задач, где застрял"],
        ["2", "pandas: чтение данных, фильтры, новые колонки, groupby", "Числа ответов по банку задач"],
        ["3", "pandas: даты, сводные, план/факт, отчёт", "Собранный отчёт по отгрузкам"],
        ["4", "SQL: JOIN, GROUP BY, подзапросы", "Сколько задач /sql/ сошлось из 12"],
        ["5", "SQL: оконные функции, CTE, кейсы", "Запросы с окнами + 2 кейса"],
        ["6", "Метрики, статистика на пальцах, Excel", "Разбор 10 ошибок из квиза"],
        ["7", "AI и LLM: промпты, проверка, метрики качества", "6 ответов из AI-практикума"],
        ["8", "Повторение и мини-проект «Отчёт по отгрузкам»", "Проект и 5 выводов"],
    ],
    [1.6, 10.2, 6.0],
)

# ---------------- недели ----------------
weeks = [
    ("Неделя 1. Python: данные и функции", [
        ("Шаг 1.", "Теория: Stepik «Поколение Python: курс для начинающих», модули 3–4 (типы данных, циклы). "
                   "Практика: /functions/ задачи 1–4."),
        ("Шаг 2.", "Теория: Stepik 58852, модули 5–6 (строки, списки, срезы). Практика: /functions/ задачи 5–8."),
        ("Шаг 3.", "Теория: словари и множества, функции с аргументами (модуль 7). Практика: /functions/ задачи 9–12; "
                   "переписать одно решение из цикла через list comprehension."),
    ], "Чем список отличается от кортежа? Когда нужен set? Что вернёт len({1, 1, 2})?"),

    ("Неделя 2. pandas: таблицы вместо циклов", [
        ("Шаг 1.", "Теория: что такое DataFrame и Series, чтение CSV, head / info / describe. "
                   "Практика: открыть data/otgruzki.csv, ответить: сколько строк, какие колонки, какая сумма кол-ва, "
                   "какие типы у колонок."),
        ("Шаг 2.", "Теория: фильтрация по условию, новая колонка. Практика: отобрать только сентябрь 2026; "
                   "добавить колонку «выручка» = кол-во × цена × (1 − скидка/100); узнать её сумму."),
        ("Шаг 3.", "Теория: sort_values, groupby, agg, count. Практика: выручка по продуктам; топ-5 клиентов; "
                   "доля неоплаченных отгрузок."),
    ], "Какое действие в Excel делает то же самое, что groupby? Что такое axis в pandas?"),

    ("Неделя 3. pandas: время, сводные, отчёт", [
        ("Шаг 1.", "Теория: даты (pd.to_datetime), месяц и квартал, сумма по месяцам. "
                   "Практика: выручка по месяцам 2026; лучший и худший месяц."),
        ("Шаг 2.", "Теория: pivot_table, merge с таблицей плана по регионам (data/plan.csv), процент выполнения. "
                   "Практика: план/факт по регионам; регионы ниже плана."),
        ("Шаг 3.", "Теория: экспорт в Excel, сортировка, простая диаграмма. Практика: собрать один лист "
                   "«Отгрузки подлокотников за 2026» на 4 блока: итоги, по месяцам, по продуктам, план/факт."),
    ], "Чем merge отличается от concat? Зачем нужен pivot_table вместо groupby?"),

    ("Неделя 4. SQL: соединения и группировки", [
        ("Шаг 1.", "Теория: INNER и LEFT JOIN, ключи, дубли после соединения. "
                   "Практика: /sql/ задачи 5–7; в Stepik «Интерактивный тренажер по SQL» (63054) — уроки про JOIN."),
        ("Шаг 2.", "Теория: GROUP BY, HAVING, COUNT(DISTINCT). Практика: /sql/ задачи 2–4; сформулировать словами, "
                   "чем WHERE отличается от HAVING."),
        ("Шаг 3.", "Теория: подзапросы, EXISTS, CASE. Практика: Stepik «SQL с нуля: 7 модулей» (300883), модуль 4 — "
                   "или первые 20 задач в бесплатном «Симуляторе SQL» karpov.courses."),
    ], "Когда LEFT JOIN даёт NULL и как это отфильтровать? Почему COUNT(*) и COUNT(колонка) разные?"),

    ("Неделя 5. SQL: окна, CTE, кейсы", [
        ("Шаг 1.", "Теория: ROW_NUMBER, RANK, DENSE_RANK, LAG/LEAD. Практика: /sql/ задачи 8–10."),
        ("Шаг 2.", "Теория: SUM() OVER (нарастающий итог), доля от общего, CTE (WITH). Практика: /sql/ задачи 11–12."),
        ("Шаг 3.", "Теория: типовые кейсы — топ-N в группе, воронка, первая покупка. "
                   "Практика: 2 задачи на окна из «Симулятора SQL» karpov.courses + записать решение словами."),
    ], "Чем RANK отличается от DENSE_RANK? Как посчитать долю строки в общей сумме одним запросом?"),

    ("Неделя 6. Метрики, статистика, Excel", [
        ("Шаг 1.", "Теория: метрики — выручка, средний чек, маржа, конверсия, ARPU, отток; план/факт. "
                   "Практика: посчитать средний чек и долю неоплаченного по otgruzki.csv, объяснить разницу."),
        ("Шаг 2.", "Теория: среднее и медиана, процентили, дисперсия, A/B-тест и p-value, ошибки I и II рода. "
                   "Практика: 15 вопросов темы analytics в /sber/, разобрать ошибки."),
        ("Шаг 3.", "Теория: Excel — сводные таблицы, ВПР/XLOOKUP, условное форматирование. "
                   "Практика: сводная по отгрузкам в Excel и та же в pandas; сказать, что быстрее."),
    ], "Почему медиана лучше среднего при выбросах? Что значит p < 0,05 простыми словами?"),

    ("Неделя 7. AI и LLM в работе аналитика", [
        ("Шаг 1.", "Теория: Stepik «Искусственный интеллект для начинающих» (275934) или «Техники работы с промптами» "
                   "(244373); конспект: токены, контекст, температура, галлюцинации. Практика: 3 промпта по схеме "
                   "роль — контекст — формат — критерии на своих рабочих задачах."),
        ("Шаг 2.", "Теория: LLM как помощник — генерация SQL и Python, разбор ошибок, суммаризация отчётов. "
                   "Практика: AI-практикум, задания 1–3."),
        ("Шаг 3.", "Теория: проверка фактов, precision и recall, что нельзя отправлять в модель (персональные данные, "
                   "ключи, выписки). Практика: AI-практикум, задания 4–6."),
    ], "Почему модель уверенно выдаёт неверный факт? Как проверить SQL, который она написала?"),

    ("Неделя 8. Повторение и проект", [
        ("Шаг 1.", "Практика: /sql/ и /functions/ на время — все 24 задачи; цель — 60 минут на всё."),
        ("Шаг 2.", "Проект «Отчёт по отгрузкам»: SQL-выгрузка → pandas → три графика → пять выводов для директора; "
                   "оформление в Word на одну страницу."),
        ("Шаг 3.", "Практика: /sber/ — все 100 вопросов, разбор ошибок; 10 вопросов вслух «как на собеседовании»."),
    ], "Что изменилось в твоих ответах за 8 недель? Какие три темы ещё сыпятся?"),
]

for name, steps, check in weeks:
    h1(name)
    for lead, text in steps:
        step(lead, text)
    small("Проверь себя: " + check)

h1("Курсы, если хочется по-крупному")
table(
    ["Курс", "Где", "Цена", "Зачем"],
    [
        ["«Поколение Python»: для начинающих", "stepik.org/course/58852", "бесплатно",
         "База Python: типы, циклы, строки, списки, функции. 500+ задач с проверкой."],
        ["«Интерактивный тренажер по SQL»", "stepik.org/course/63054", "бесплатно",
         "SQL с нуля: 173 задачи, JOIN, GROUP BY, подзапросы."],
        ["«SQL с нуля: 7 модулей»", "stepik.org/course/300883", "бесплатно",
         "194 задачи на одном наборе данных: от SELECT до CTE и метрик."],
        ["«Симулятор SQL»", "karpov.courses/simulator-sql", "бесплатно (регистрация)",
         "150 задач в PostgreSQL и Redash; ближе всего к реальной работе аналитика."],
        ["«Основы статистики»", "stepik.org (поиск по названию)", "бесплатно",
         "Если захочешь глубже: средние, дисперсия, гипотезы, A/B."],
        ["«Искусственный интеллект для начинающих»", "stepik.org/course/275934", "бесплатно",
         "Как работают нейросети, промпты, анализ таблиц через ИИ."],
        ["«Техники работы с промптами»", "stepik.org/course/244373", "бесплатно",
         "Few-shot, chain-of-thought, промпты под бизнес-задачи."],
        ["«AI for Everyone» (Andrew Ng)", "coursera.org (бесплатно слушать)", "бесплатно",
         "Английский, 4 недели по 2 часа: как ИИ встраивается в бизнес-процессы."],
    ],
    [5.0, 4.4, 2.6, 5.8],
)

h1("Как сдавать работу")
bullet("Один раз в неделю — одна строка в чат: «неделя N: сделано, застрял на …». Без отчётов и таблиц, просто факт.")
bullet("Задачи присылай текстом кода или числами — я запущу и скажу, где ошибка и почему, разберу по шагам.")
bullet("Ошибки не прячем: они и есть материал. Каждую разобранную ошибку записываем одной фразой в дневник.")
bullet("Раз в две недели — короткий срез: что понял, что нет, что непонятно объяснить словами. Это и есть подготовка к собеседованию.")

h1("Чек-лист прогресса")
table(
    ["Неделя", "Тема", "Сдано"],
    [[str(i), t, ""] for i, t in enumerate([
        "Python: данные и функции", "pandas: таблицы", "pandas: отчёты",
        "SQL: JOIN и GROUP BY", "SQL: окна и кейсы", "Метрики, статистика, Excel",
        "AI и LLM", "Повторение и проект"], 1)],
    [1.6, 12.4, 3.8],
)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(12)
r = p.add_run("Файл данных: data/otgruzki.csv (48 строк) и data/plan.csv (план по регионам). "
              "Задания по pandas — в файле «Задания_pandas.docx», задания по ИИ — в «AI_практикум.docx».")
r.italic = True
r.font.size = Pt(9)
r.font.color.rgb = GREY

doc.save("/root/projects/learn/План_обучения_8_недель.docx")
print("ok")
