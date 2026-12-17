# -*- coding: utf-8 -*-
"""AI-практикум для аналитика: 6 заданий с разбором -> docx."""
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
s.left_margin = s.right_margin = Cm(1.7)
s.top_margin = s.bottom_margin = Cm(1.5)
st = doc.styles["Normal"]
st.font.name = "Arial"
st.font.size = Pt(10.5)
st.font.color.rgb = DARK
st._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(0)
st.paragraph_format.line_spacing = 1.12


def shade(par, color):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    pPr.append(shd)


def title(t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(20)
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
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(t)
    r.bold = True
    r.font.size = Pt(12.5)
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


def para(t, lead=None, size=10.5, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    if lead:
        r0 = p.add_run(lead)
        r0.bold = True
        r0.font.size = Pt(size)
        r0.font.color.rgb = WINE
    r = p.add_run(t)
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return p


def quote(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(t)
    r.italic = True
    r.font.size = Pt(10)
    r.font.color.rgb = GREY


def mono(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_together = True
    r = p.add_run(t)
    r.font.name = "Consolas"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    r.font.size = Pt(9.5)


def table(headers, rows, widths):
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


title("AI-практика для аналитика: 6 заданий")
sub("К неделе 7  ·  ~40 минут  ·  отвечай текстом в чат, я проверю")

box("Главное про LLM. Модель предсказывает следующий токен, а не ищет истину: она не «знает» цифр, "
    "ставок и норм — она их правдоподобно угадывает, часто уверенно и неверно. Поэтому: промпт задаёт "
    "рамку; числа и нормативку бери из документа, а не из ответа модели; чем уже задача и яснее формат, "
    "тем лучше результат. Модель — стажёр, который быстро пишет и не устаёт, но всё сдаёт без проверки.")

h1("Схема рабочего промпта")
para("Роль (кто ты) → Контекст и данные (что дано) → Задача (что сделать) → Формат и ограничения "
     "(в каком виде, чего не делать) → Критерий (как пойму, что результат годный).")
quote("Плохо: «Напиши сводку по продажам».")
quote("Хорошо: «Ты аналитик мебельного производства. Данные: 48 отгрузок подлокотников за сентябрь 2026, "
      "выручка 140 364 ₽, 4 отгрузки. Сделай сводку для директора: 5 строк, каждая — вывод с цифрой, "
      "в конце 2 рекомендации. Не выдумывай числа, которых нет в данных; если данных не хватает — скажи об этом».")

h1("Задание 1. Переписать промпт")
para("Возьми плохой промпт «Напиши сводку по продажам» и перепиши его под конкретную задачу: сводка "
     "директору по отгрузкам подлокотников за сентябрь 2026 (данные — в файле otgruzki.csv, выручку считаешь сам). "
     "В промпте должны быть все пять частей схемы.")
para("Проверь себя: есть роль? заданы данные и период? задан формат (сколько строк, какие цифры)? есть "
     "запрет выдумывать? есть критерий годного результата?", size=9.5, color=GREY)

h1("Задание 2. Достать данные из текста")
para("Отправь модели пять отзывов клиентов (можно взять из своих или придумать) и попроси вернуть таблицу: "
     "клиент, продукт, проблема, эмоция (негатив / нейтрально / позитив), нужен ли ответ. Затем сверь "
     "построчно: где модель ошиблась и почему — поняла ли она сарказм, не выдумала ли продукт.")
table(["Отзыв", "Что проверить"], [
    ["«Спасибо, всё пришло быстро. Но обещали доставку за 2 дня, а везли 5»", "Эмоция смешанная, проблема — срок доставки"],
    ["«Ну конечно, “премиум” — как всегда»", "Сарказм: на деле недовольство качеством"],
    ["«Подлокотники норм, менеджер молодец»", "Позитив, продукт указан"],
    ["«Третий раз звоните — я уже оплатил!»", "Негатив, тема — звонки по оплате"],
    ["«Идеально, как раз под наш диван»", "Позитив, без проблемы"],
], [9.0, 8.0])

h1("Задание 3. Проверить SQL, который написал ИИ")
para("Модель написала запрос: найти клиентов, у которых больше одной отгрузки за сентябрь 2026, и вывести их выручку.")
mono("SELECT клuent, SUM(выручка)\nFROM otgruzki\nWHERE дата LIKE '2026-09%' AND COUNT(*) > 1\nGROUP BY клиент")
para("Найди две ошибки. Подсказка: одна — про то, где можно ставить условие на количество; вторая — про "
     "синтаксис: COUNT в WHERE.")
para("Ответ: условие на COUNT ставится в HAVING, а не в WHERE; столбец назван с опечаткой "
     "(«клuent»). Правильно:", lead="Разбор. ")
mono("SELECT клиент, SUM(выручка) AS выручка\nFROM otgruzki\nWHERE дата LIKE '2026-09%'\n"
     "GROUP BY клиент\nHAVING COUNT(*) > 1\nORDER BY выручка DESC")
para("Правило: любой SQL от модели прогоняй на маленькой выборке и сверяй число строк с ручным подсчётом.")

h1("Задание 4. Поймать галлюцинацию")
para("Спроси у модели три конкретных факта с цифрами (например: ключевая ставка ЦБ на сегодня, доля Сбера "
     "на рынке ипотеки, срок зачисления средств на вклад). Попроси указать источники. Затем проверь каждый "
     "факт на сайте ЦБ, банка или в документе.")
para("Вывод: модель годится для объяснения и формулировок, но не как источник цифр. Если число важно — "
     "оно должно быть взято из документа или базы.", lead="Разбор. ")

h1("Задание 5. Метрики качества (precision / recall)")
para("Модель должна найти жалобы среди 12 писем. Она отобрала 8 писем, из них 6 оказались реальными "
     "жалобами; всего жалоб в корпусе 10. Посчитай precision, recall и F1.")
para("Precision = сколько из отобранных оказались верными: 6 / 8 = 75 %. "
     "Recall = сколько из всех настоящих жалоб нашлось: 6 / 10 = 60 %. "
     "F1 = 2 × precision × recall / (precision + recall) = 2 × 0,75 × 0,60 / 1,35 ≈ 0,667.", lead="Разбор. ")
para("Зачем аналитику: precision важна, когда ошибка стоит дорого (ложная блокировка карты — клиент злится); "
     "recall — когда дорого пропустить (пропущенная жалоба = потерянный клиент).")

h1("Задание 6. Что нельзя отправлять в LLM")
para("Напиши пять примеров данных, которые нельзя вставлять в чат с нейросетью, и объясни почему. "
     "Сверь с разбором.")
para("Паспортные данные, телефоны и адреса клиентов; номера карт и выписки; коммерческая тайна — "
     "цены, условия договоров, планы; ключи API и пароли; внутренние документы с ограничением доступа. "
     "Правило: обезличивай — заменяй ФИО на «клиент А», суммы масштабируй, если нужна только логика.", lead="Разбор. ")

h1("Что повесить над столом")
mono("1) Хороший промпт = роль + данные + задача + формат + критерий.\n"
     "2) Числа — из документа, не из модели.\n"
     "3) Любой код от ИИ — запустить и сверить на маленьком примере.\n"
     "4) Персональные данные и ключи — не отправлять.\n"
     "5) Модель — для черновика; решение и проверка — на тебе.")

doc.save("/root/projects/learn/AI_практикум.docx")
print("ok")
