"""
Генератор продающей презентации (PowerPoint) для системы DiabetesAI.

Запуск: python docs/generate_pptx.py
Результат: docs/DiabetesAI_Sales_Presentation.pptx
"""

from pathlib import Path

from typing import Optional

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt, Emu
from pptx.util import Cm

# ─── Константы ───────────────────────────────────────────────────────────────
W = Inches(13.33)   # Ширина слайда (widescreen 16:9)
H = Inches(7.5)     # Высота слайда

C_PRIMARY   = RGBColor(0x1B, 0x4F, 0x8C)   # медицинский синий
C_SECONDARY = RGBColor(0x27, 0xAE, 0x60)   # зелёный (успех)
C_ACCENT    = RGBColor(0xE7, 0x4C, 0x3C)   # красный (риск)
C_ORANGE    = RGBColor(0xE6, 0x7E, 0x22)   # оранжевый
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_LIGHT     = RGBColor(0xF0, 0xF4, 0xF8)   # светло-серый фон
C_DARK      = RGBColor(0x2C, 0x3E, 0x50)   # тёмный текст
C_GRAY      = RGBColor(0x95, 0xA5, 0xA6)   # серый


# ─── Вспомогательные функции ─────────────────────────────────────────────────

def _new_slide(prs: Presentation, layout_idx: int = 6):
    """Добавить слайд с указанным лейаутом (6 = blank)."""
    layout = prs.slide_layouts[layout_idx]
    return prs.slides.add_slide(layout)


def _add_rect(slide, left, top, width, height,
              fill_color: RGBColor, line_color: Optional[RGBColor] = None):
    """Добавить прямоугольник с заливкой."""
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height,
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
    else:
        shape.line.fill.background()
    return shape


def _add_textbox(slide, text, left, top, width, height,
                 font_size=18, bold=False, italic=False,
                 color: RGBColor = C_DARK,
                 align: PP_ALIGN = PP_ALIGN.LEFT,
                 word_wrap=True):
    """Добавить текстовый блок."""
    txb = slide.shapes.add_textbox(left, top, width, height)
    tf = txb.text_frame
    tf.word_wrap = word_wrap
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txb


def _header_bar(slide, title: str, subtitle: str = ""):
    """Синяя шапка слайда с заголовком."""
    _add_rect(slide, 0, 0, W, Inches(1.3), C_PRIMARY)
    _add_textbox(
        slide, title,
        Inches(0.4), Inches(0.1),
        Inches(10), Inches(0.7),
        font_size=24, bold=True, color=C_WHITE,
    )
    if subtitle:
        _add_textbox(
            slide, subtitle,
            Inches(0.4), Inches(0.75),
            Inches(10), Inches(0.45),
            font_size=13, italic=True, color=RGBColor(0xBD, 0xD7, 0xF4),
        )


def _footer(slide, text: str = "DiabetesAI © 2025  |  Конфиденциально  |  Прототип"):
    _add_rect(slide, 0, H - Inches(0.35), W, Inches(0.35), C_LIGHT)
    _add_textbox(
        slide, text,
        Inches(0.3), H - Inches(0.35),
        W - Inches(0.6), Inches(0.35),
        font_size=9, color=C_GRAY, align=PP_ALIGN.CENTER,
    )


def _bullet_box(slide, items: list[str], left, top, width, height,
                font_size=14, color: RGBColor = C_DARK, marker="▸ "):
    txb = slide.shapes.add_textbox(left, top, width, height)
    tf = txb.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = marker + item
        run.font.size = Pt(font_size)
        run.font.color.rgb = color


def _stat_card(slide, value: str, label: str, left, top,
               bg_color: RGBColor = C_PRIMARY, text_color: RGBColor = C_WHITE):
    w, h = Inches(2.8), Inches(1.4)
    _add_rect(slide, left, top, w, h, bg_color)
    _add_textbox(
        slide, value, left, top + Inches(0.1), w, Inches(0.75),
        font_size=30, bold=True, color=text_color, align=PP_ALIGN.CENTER,
    )
    _add_textbox(
        slide, label, left, top + Inches(0.75), w, Inches(0.6),
        font_size=12, color=text_color, align=PP_ALIGN.CENTER,
    )


# ─── Слайды ─────────────────────────────────────────────────────────────────

def slide_title(prs: Presentation):
    """Слайд 1: Титульный."""
    slide = _new_slide(prs)
    # Фон: левая синяя часть
    _add_rect(slide, 0, 0, Inches(7.5), H, C_PRIMARY)
    # Декоративные полосы
    _add_rect(slide, 0, H - Inches(0.6), Inches(7.5), Inches(0.15), C_SECONDARY)
    _add_rect(slide, 0, H - Inches(0.45), Inches(7.5), Inches(0.45), RGBColor(0x15, 0x3C, 0x6C))

    _add_textbox(
        slide, "🩺 DiabetesAI",
        Inches(0.5), Inches(1.2), Inches(6.5), Inches(1.2),
        font_size=44, bold=True, color=C_WHITE,
    )
    _add_textbox(
        slide,
        "Система ИИ-скрининга\nсахарного диабета 2 типа",
        Inches(0.5), Inches(2.5), Inches(6.5), Inches(1.5),
        font_size=22, color=RGBColor(0xBD, 0xD7, 0xF4),
    )
    _add_textbox(
        slide,
        "Раннее выявление · Персонализированный риск · Клинические рекомендации",
        Inches(0.5), Inches(4.0), Inches(6.5), Inches(0.8),
        font_size=13, italic=True, color=RGBColor(0x85, 0xC1, 0xE9),
    )
    _add_textbox(
        slide, "Май 2025  |  Конфиденциально",
        Inches(0.5), H - Inches(1.0), Inches(5), Inches(0.5),
        font_size=11, color=C_GRAY,
    )

    # Правая светлая часть — ключевые цифры
    _add_rect(slide, Inches(7.5), 0, Inches(5.83), H, C_LIGHT)
    _add_textbox(
        slide, "Глобальный контекст",
        Inches(7.8), Inches(0.5), Inches(5), Inches(0.6),
        font_size=16, bold=True, color=C_PRIMARY,
    )
    stats = [
        ("537 млн", "человек с диабетом в мире (2021)"),
        ("50%",     "не знают о своём диагнозе"),
        ("966 млрд $", "глобальные затраты на лечение/год"),
        ("58%",     "снижение риска при раннем вмешательстве"),
    ]
    for i, (val, lbl) in enumerate(stats):
        _stat_card(slide, val, lbl,
                   Inches(7.8), Inches(1.3) + i * Inches(1.55),
                   bg_color=C_PRIMARY if i % 2 == 0 else C_SECONDARY)


def slide_problem(prs: Presentation):
    """Слайд 2: Проблема."""
    slide = _new_slide(prs)
    _header_bar(slide, "Проблема: невидимая эпидемия",
                "СД2 — масштаб и системные провалы диагностики")

    _add_textbox(
        slide, "Сахарный диабет 2 типа растёт быстрее прогнозов",
        Inches(0.4), Inches(1.5), Inches(12.5), Inches(0.6),
        font_size=18, bold=True, color=C_PRIMARY,
    )

    left_items = [
        "537 млн больных СД2 в мире (IDF, 2021) → 783 млн к 2045 г.",
        "В России: >5,1 млн официально диагностированных; реальная цифра — ~13 млн.",
        "50%+ пациентов диагностируются на стадии осложнений.",
        "Средняя задержка диагноза от начала болезни — 4–7 лет.",
    ]
    _bullet_box(slide, left_items, Inches(0.4), Inches(2.2), Inches(6.0), Inches(3.0),
                font_size=14, color=C_DARK)

    right_items = [
        "Осложнения обходятся в 10–15× дороже профилактики.",
        "Диабетическая ретинопатия → слепота (1-я причина в мире).",
        "Нефропатия → диализ (~$50 000 в год на пациента).",
        "Сердечно-сосудистая смертность в 2–4× выше.",
    ]
    _bullet_box(slide, right_items, Inches(7.0), Inches(2.2), Inches(5.8), Inches(3.0),
                font_size=14, color=C_ACCENT)

    _add_rect(slide, Inches(6.7), Inches(1.5), Inches(0.02), Inches(4.0), C_GRAY)

    _add_textbox(slide, "⚠️ Экономический ущерб", Inches(7.0), Inches(1.5),
                 Inches(5.5), Inches(0.5), font_size=15, bold=True, color=C_ACCENT)

    _footer(slide)


def slide_solution(prs: Presentation):
    """Слайд 3: Решение."""
    slide = _new_slide(prs)
    _header_bar(slide, "Решение: DiabetesAI",
                "ИИ-скрининг за 2 минуты — до лабораторного визита")

    _add_textbox(
        slide,
        "DiabetesAI вычисляет индивидуальную вероятность СД2 по 8 клиническим "
        "параметрам и предоставляет врачу или пациенту понятный результат с "
        "персонализированными рекомендациями.",
        Inches(0.4), Inches(1.5), Inches(12.5), Inches(0.9),
        font_size=14, color=C_DARK,
    )

    cards = [
        ("🎯", "Точность", "AUC-ROC ~0.84\nна валидационной\nвыборке PIMA"),
        ("⚡", "Скорость", "Результат за\n< 2 секунды\nбез лаборатории"),
        ("💡", "Объяснимость", "Вклад каждого\nфактора риска\nдля пациента"),
        ("📋", "Действия", "5–7 конкретных\nрекомендаций\nпо уровню риска"),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        x = Inches(0.4) + i * Inches(3.2)
        _add_rect(slide, x, Inches(2.6), Inches(3.0), Inches(3.6), C_PRIMARY)
        _add_textbox(slide, icon, x, Inches(2.7), Inches(3.0), Inches(0.7),
                     font_size=26, align=PP_ALIGN.CENTER, color=C_WHITE)
        _add_textbox(slide, title, x, Inches(3.4), Inches(3.0), Inches(0.55),
                     font_size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        _add_textbox(slide, desc, x, Inches(3.95), Inches(3.0), Inches(1.8),
                     font_size=13, color=RGBColor(0xBD, 0xD7, 0xF4),
                     align=PP_ALIGN.CENTER)

    _footer(slide)


def slide_how_it_works(prs: Presentation):
    """Слайд 4: Как работает система."""
    slide = _new_slide(prs)
    _header_bar(slide, "Как работает DiabetesAI",
                "Три шага от ввода данных до рекомендаций")

    steps = [
        ("1", "Ввод данных",
         "Врач или пациент вводит:\n• Возраст, рост, вес (→ИМТ)\n"
         "• Глюкоза натощак\n• АД, семейный анамнез\n• Кол-во беременностей",
         C_PRIMARY),
        ("2", "ИИ-анализ",
         "Gradient Boosting модель:\n• 200 деревьев решений\n"
         "• Медианная импутация\n• 5-кратная кросс-валидация\n• Вычисление вероятности",
         C_SECONDARY),
        ("3", "Результат",
         "Вывод системы:\n• Вероятность (0–100%)\n• Уровень риска (3 класса)\n"
         "• Ключевые факторы\n• Клинические рекомендации",
         C_ORANGE),
    ]

    for i, (num, title, body, color) in enumerate(steps):
        x = Inches(0.5) + i * Inches(4.2)
        _add_rect(slide, x, Inches(1.5), Inches(3.9), Inches(5.3), color)
        _add_textbox(slide, num, x, Inches(1.55), Inches(3.9), Inches(0.8),
                     font_size=36, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        _add_textbox(slide, title, x, Inches(2.4), Inches(3.9), Inches(0.65),
                     font_size=17, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        _add_rect(slide, x + Inches(0.2), Inches(3.05),
                  Inches(3.5), Inches(0.03), C_WHITE)
        _add_textbox(slide, body, x + Inches(0.2), Inches(3.1), Inches(3.5), Inches(2.5),
                     font_size=12, color=C_WHITE)

        if i < 2:
            _add_textbox(slide, "→", x + Inches(3.95), Inches(3.5), Inches(0.4), Inches(0.5),
                         font_size=24, bold=True, color=C_GRAY, align=PP_ALIGN.CENTER)

    _footer(slide)


def slide_accuracy(prs: Presentation):
    """Слайд 5: Точность модели."""
    slide = _new_slide(prs)
    _header_bar(slide, "Точность модели",
                "Верифицированные показатели на датасете PIMA Indians Diabetes (UCI ML)")

    metrics = [
        ("~80%",  "Accuracy\n(5-fold CV)", C_PRIMARY),
        ("~0.84", "AUC-ROC\n(5-fold CV)", C_SECONDARY),
        ("~0.71", "F1-Score\n(класс «диабет»)", C_ORANGE),
        ("~73%",  "Sensitivity\n(выявление больных)", C_ACCENT),
    ]

    for i, (val, lbl, color) in enumerate(metrics):
        x = Inches(0.6) + i * Inches(3.15)
        _add_rect(slide, x, Inches(1.6), Inches(2.85), Inches(1.8), color)
        _add_textbox(slide, val, x, Inches(1.65), Inches(2.85), Inches(0.95),
                     font_size=36, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        _add_textbox(slide, lbl, x, Inches(2.6), Inches(2.85), Inches(0.75),
                     font_size=11, color=C_WHITE, align=PP_ALIGN.CENTER)

    _add_textbox(
        slide, "Сравнение с опубликованными результатами на PIMA (Kavakiotis et al., 2017):",
        Inches(0.4), Inches(3.65), Inches(12.5), Inches(0.5),
        font_size=13, bold=True, color=C_PRIMARY,
    )

    comp_data = [
        ("Алгоритм",             "Accuracy", "AUC-ROC", "Источник"),
        ("Logistic Regression",  "~76%",     "~0.82",   "Benchmark"),
        ("Random Forest",        "~78%",     "~0.83",   "Kavakiotis 2017"),
        ("Gradient Boosting ✓",  "~80%",     "~0.84",   "DiabetesAI"),
        ("XGBoost (лучший)",     "~81%",     "~0.85",   "Khanam & Foo 2021"),
    ]

    row_h = Inches(0.45)
    col_w = [Inches(4.2), Inches(2.2), Inches(2.2), Inches(3.5)]
    cols_x = [Inches(0.4), Inches(4.65), Inches(6.9), Inches(9.15)]
    top_y = Inches(4.2)

    for r_i, row_data in enumerate(comp_data):
        bg = C_PRIMARY if r_i == 0 else (RGBColor(0xE8, 0xF5, 0xE9) if "✓" in row_data[0] else C_WHITE)
        for c_i, (val, cx, cw) in enumerate(zip(row_data, cols_x, col_w)):
            _add_rect(slide, cx, top_y + r_i * row_h, cw, row_h, bg,
                      line_color=RGBColor(0xD6, 0xE0, 0xEA))
            txt_color = C_WHITE if r_i == 0 else (C_SECONDARY if "✓" in row_data[0] else C_DARK)
            _add_textbox(slide, val, cx + Inches(0.05), top_y + r_i * row_h,
                         cw - Inches(0.1), row_h,
                         font_size=11, bold=(r_i == 0), color=txt_color)

    _footer(slide)


def slide_use_cases(prs: Presentation):
    """Слайд 6: Варианты применения."""
    slide = _new_slide(prs)
    _header_bar(slide, "Применение DiabetesAI",
                "Продукт применим в нескольких медицинских и коммерческих сегментах")

    use_cases = [
        ("🏥", "Первичное\nздравоохранение",
         "Скрининг на приёме у терапевта. Сокращает время до постановки диагноза.",
         C_PRIMARY),
        ("🏢", "Корпоративные\nпрограммы здоровья",
         "Ежегодная диагностика сотрудников. Снижение нетрудоспособности.",
         C_SECONDARY),
        ("📱", "Телемедицина\nи цифровое здоровье",
         "Встроенный модуль в мобильные приложения и вебплатформы.",
         C_ORANGE),
        ("🛡️", "Страховые\nкомпании",
         "Оценка рисков при андеррайтинге. Персонализация полисов ДМС.",
         C_ACCENT),
    ]

    for i, (icon, title, desc, color) in enumerate(use_cases):
        x = Inches(0.4) + (i % 2) * Inches(6.4)
        y = Inches(1.6) + (i // 2) * Inches(2.5)
        _add_rect(slide, x, y, Inches(6.0), Inches(2.2), color)
        _add_textbox(slide, icon, x + Inches(0.2), y + Inches(0.15),
                     Inches(0.8), Inches(0.8), font_size=28, color=C_WHITE)
        _add_textbox(slide, title, x + Inches(1.05), y + Inches(0.15),
                     Inches(4.5), Inches(0.85), font_size=16, bold=True, color=C_WHITE)
        _add_textbox(slide, desc, x + Inches(1.05), y + Inches(0.95),
                     Inches(4.7), Inches(1.0), font_size=12, color=C_WHITE)

    _footer(slide)


def slide_roi(prs: Presentation):
    """Слайд 7: Экономический эффект."""
    slide = _new_slide(prs)
    _header_bar(slide, "Экономический эффект",
                "Обоснование инвестиций: конкретные цифры")

    _add_textbox(
        slide,
        "Стоимость диагностики и лечения СД2 многократно превышает "
        "затраты на профилактику и раннее выявление",
        Inches(0.4), Inches(1.45), Inches(12.5), Inches(0.6),
        font_size=14, color=C_DARK,
    )

    roi_items = [
        ("💰", "Стоимость 1 пациента с запущенным СД2",
         "~$85 000 суммарных затрат на лечение осложнений за 10 лет (ADA, 2023)"),
        ("✅", "Стоимость скрининга + раннего вмешательства",
         "~$1 200–2 000 на пациента в год программы профилактики"),
        ("📊", "ROI корпоративной программы здоровья",
         "Снижение нетрудоспособности на 15–25% + экономия на страховых выплатах"),
        ("🎯", "Реальная экономия (DPP, NIDDK, 2022)",
         "$5 800 на участника программы профилактики за 3 года vs. стандартный уход"),
    ]

    for i, (icon, title, desc) in enumerate(roi_items):
        x = Inches(0.5) + (i % 2) * Inches(6.3)
        y = Inches(2.2) + (i // 2) * Inches(2.0)
        _add_rect(slide, x, y, Inches(5.9), Inches(1.7), C_LIGHT,
                  line_color=RGBColor(0xD6, 0xE0, 0xEA))
        _add_textbox(slide, icon, x + Inches(0.15), y + Inches(0.1),
                     Inches(0.7), Inches(0.7), font_size=22, color=C_PRIMARY)
        _add_textbox(slide, title, x + Inches(0.9), y + Inches(0.1),
                     Inches(4.8), Inches(0.55), font_size=13, bold=True, color=C_PRIMARY)
        _add_textbox(slide, desc, x + Inches(0.9), y + Inches(0.65),
                     Inches(4.8), Inches(0.9), font_size=12, color=C_DARK)

    _footer(slide)


def slide_technology(prs: Presentation):
    """Слайд 8: Технологии и безопасность."""
    slide = _new_slide(prs)
    _header_bar(slide, "Технологии и безопасность",
                "Современный стек, обеспечивающий надёжность и масштабирование")

    left_items = [
        "Python 3.11 + Streamlit — production-ready веб-фреймворк",
        "scikit-learn GradientBoosting — интерпретируемая ML-модель",
        "Plotly — интерактивная визуализация",
        "Containerization-ready (Docker, Kubernetes)",
        "REST API интеграция в любую МИС/ЭМК",
        "Облачный деплой: Yandex Cloud, AWS, Azure",
    ]
    _add_textbox(
        slide, "⚙️ Технологический стек",
        Inches(0.4), Inches(1.5), Inches(6.0), Inches(0.5),
        font_size=16, bold=True, color=C_PRIMARY,
    )
    _bullet_box(slide, left_items, Inches(0.4), Inches(2.1), Inches(6.0), Inches(3.5),
                font_size=13, color=C_DARK)

    right_items = [
        "Данные не сохраняются — обработка в памяти сессии",
        "HTTPS-шифрование при деплое",
        "Соответствие GDPR / ФЗ-152 (персональные данные)",
        "Аудит модели на bias (дискриминация по полу/возрасту)",
        "Версионирование модели (model registry)",
        "Поддержка мониторинга drift (Evidently AI)",
    ]
    _add_textbox(
        slide, "🔒 Безопасность и соответствие",
        Inches(7.0), Inches(1.5), Inches(6.0), Inches(0.5),
        font_size=16, bold=True, color=C_ACCENT,
    )
    _bullet_box(slide, right_items, Inches(7.0), Inches(2.1), Inches(5.9), Inches(3.5),
                font_size=13, color=C_DARK)

    _add_rect(slide, Inches(6.7), Inches(1.5), Inches(0.02), Inches(4.5), C_GRAY)
    _footer(slide)


def slide_roadmap(prs: Presentation):
    """Слайд 9: Дорожная карта."""
    slide = _new_slide(prs)
    _header_bar(slide, "Дорожная карта",
                "От прототипа к сертифицированному продукту")

    phases = [
        ("Q3 2025", "Прототип\n(текущий этап)",
         ["Базовый ML-скрининг", "Веб-интерфейс", "Демо на PIMA-датасете"],
         C_SECONDARY),
        ("Q4 2025", "Пилот",
         ["Ретроспективная\nвалидация", "Интеграция с ЭМК", "50–200 пилотных пациентов"],
         C_PRIMARY),
        ("Q1 2026", "Расширение",
         ["Мультипопуляционные\nданные", "API для МИС", "Мобильный интерфейс"],
         C_ORANGE),
        ("Q2–Q3 2026", "Сертификация",
         ["Регуляторная\nподача (РФ / ЕС)", "Продуктовый запуск", "Коммерческие контракты"],
         C_ACCENT),
    ]

    for i, (period, phase, milestones, color) in enumerate(phases):
        x = Inches(0.4) + i * Inches(3.2)
        # Полоса прогресса
        _add_rect(slide, x, Inches(2.0), Inches(3.0), Inches(0.15), color)
        _add_textbox(slide, period, x, Inches(1.5), Inches(3.0), Inches(0.4),
                     font_size=12, bold=True, color=color, align=PP_ALIGN.CENTER)
        _add_rect(slide, x, Inches(2.2), Inches(3.0), Inches(4.8), C_LIGHT,
                  line_color=color)
        _add_textbox(slide, phase, x + Inches(0.1), Inches(2.3), Inches(2.8), Inches(0.65),
                     font_size=14, bold=True, color=color)
        _bullet_box(slide, milestones,
                    x + Inches(0.1), Inches(2.95), Inches(2.8), Inches(3.8),
                    font_size=12, color=C_DARK, marker="• ")

    _footer(slide)


def slide_cta(prs: Presentation):
    """Слайд 10: Призыв к действию."""
    slide = _new_slide(prs)
    _add_rect(slide, 0, 0, W, H, C_PRIMARY)
    _add_rect(slide, 0, H - Inches(0.8), W, Inches(0.8), RGBColor(0x15, 0x3C, 0x6C))
    _add_rect(slide, 0, H - Inches(0.85), W, Inches(0.07), C_SECONDARY)

    _add_textbox(
        slide, "🩺 DiabetesAI",
        Inches(1), Inches(0.9), Inches(11), Inches(1.1),
        font_size=42, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER,
    )
    _add_textbox(
        slide, "Готовы предотвратить диабет у ваших пациентов\nи сотрудников?",
        Inches(1), Inches(2.1), Inches(11), Inches(1.1),
        font_size=22, color=RGBColor(0xBD, 0xD7, 0xF4), align=PP_ALIGN.CENTER,
    )

    next_steps = [
        "📅  Запланируйте демо-сессию (30 мин)",
        "📊  Получите оценку ROI для вашей организации",
        "🤝  Обсудите условия пилотного проекта",
    ]
    for i, step in enumerate(next_steps):
        _add_textbox(
            slide, step,
            Inches(3.0), Inches(3.5) + i * Inches(0.7), Inches(7.5), Inches(0.6),
            font_size=16, color=C_WHITE, align=PP_ALIGN.CENTER,
        )

    _add_textbox(
        slide, "contact@diabetesai.ru  |  +7 (495) 000-00-00  |  diabetesai.ru",
        Inches(1), Inches(6.0), Inches(11), Inches(0.5),
        font_size=14, color=RGBColor(0x85, 0xC1, 0xE9), align=PP_ALIGN.CENTER,
    )
    _add_textbox(
        slide, "DiabetesAI © 2025  |  Конфиденциально  |  Прототип для оценки",
        Inches(1), H - Inches(0.75), Inches(11), Inches(0.4),
        font_size=10, color=C_GRAY, align=PP_ALIGN.CENTER,
    )


# ─── Главная функция ─────────────────────────────────────────────────────────

def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H

    slide_title(prs)
    slide_problem(prs)
    slide_solution(prs)
    slide_how_it_works(prs)
    slide_accuracy(prs)
    slide_use_cases(prs)
    slide_roi(prs)
    slide_technology(prs)
    slide_roadmap(prs)
    slide_cta(prs)

    return prs


def main():
    prs = build_presentation()
    output_path = Path(__file__).parent / "DiabetesAI_Sales_Presentation.pptx"
    prs.save(str(output_path))
    print(f"✅ Презентация сохранена: {output_path}")


if __name__ == "__main__":
    main()
