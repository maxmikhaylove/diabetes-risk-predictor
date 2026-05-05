"""
Генератор технической документации (Word) для системы DiabetesAI.

Запуск: python docs/generate_word.py
Результат: docs/DiabetesAI_Technical_Document.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt, RGBColor, Cm


# ─── Цветовая палитра ─────────────────────────────────────────────────────────
PRIMARY   = RGBColor(0x1B, 0x4F, 0x8C)   # #1B4F8C — медицинский синий
SECONDARY = RGBColor(0x27, 0xAE, 0x60)   # #27AE60 — зелёный
ACCENT    = RGBColor(0xC0, 0x39, 0x2B)   # #C0392B — красный
DARK      = RGBColor(0x2C, 0x3E, 0x50)   # #2C3E50 — тёмно-серый
GRAY      = RGBColor(0x7F, 0x8C, 0x8D)   # #7F8C8D — серый


def _set_cell_bg(cell, hex_color: str):
    """Заливка ячейки таблицы."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _heading(doc: Document, text: str, level: int, color: RGBColor = PRIMARY):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = color
    return h


def _para(doc: Document, text: str, bold=False, italic=False, size_pt=11,
          color: RGBColor = DARK, space_before=0, space_after=6) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.size  = Pt(size_pt)
    run.font.color.rgb = color


def _table_header_row(table, headers: list[str]):
    """Первая строка таблицы с синим фоном и белым текстом."""
    row = table.rows[0]
    for i, header in enumerate(headers):
        cell = row.cells[i]
        cell.text = ""
        _set_cell_bg(cell, "1B4F8C")
        run = cell.paragraphs[0].add_run(header)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER


def build_document() -> Document:
    doc = Document()

    # Поля страницы
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(2.0)

    # ── Титульная страница ──────────────────────────────────────────────────
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_para.paragraph_format.space_before = Pt(60)
    run = title_para.add_run("DiabetesAI")
    run.bold = True
    run.font.size = Pt(32)
    run.font.color.rgb = PRIMARY

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run(
        "Система ИИ-скрининга сахарного диабета 2 типа\n"
        "Техническое описание и руководство пользователя"
    ).font.size = Pt(16)

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.paragraph_format.space_before = Pt(40)
    meta.add_run(
        "Версия: 1.0.0-prototype\n"
        "Дата: Май 2025\n"
        "Классификация: Прототип для демонстрации и оценки"
    ).font.color.rgb = GRAY

    doc.add_page_break()

    # ── 1. Введение ────────────────────────────────────────────────────────
    _heading(doc, "1. Введение и обоснование выбора нозологии", 1)

    _para(doc, "1.1 Контекст", bold=True, size_pt=12)
    _para(doc,
        "Сахарный диабет 2 типа (СД2) — хроническое метаболическое заболевание, "
        "связанное с инсулинорезистентностью и относительной недостаточностью секреции "
        "инсулина β-клетками поджелудочной железы. По данным Международной федерации "
        "диабета (IDF Diabetes Atlas, 10-е издание, 2021), в мире насчитывается "
        "537 миллионов взрослых с диабетом, из них 90% — СД2. К 2045 году их число "
        "прогнозируется на уровне 783 миллиона человек.")

    _para(doc, "Ключевые эпидемиологические факты:", bold=True)
    facts = [
        "Около 240 млн человек (44%) с СД2 не знают о своём диагнозе.",
        "Ежегодные глобальные расходы на лечение диабета превысили 966 млрд USD в 2021 г.",
        "СД2 в 2–4 раза повышает риск сердечно-сосудистых заболеваний.",
        "Диабетическая нефропатия — ведущая причина хронической почечной недостаточности.",
        "Программа изменения образа жизни снижает риск прогрессии предиабета в СД2 "
        "на 58% (NIDDK Diabetes Prevention Program, NEJM, 2002).",
    ]
    for f in facts:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(f)

    _para(doc, "1.2 Обоснование выбора СД2 для ИИ-скрининга", bold=True, size_pt=12)
    _para(doc,
        "СД2 является оптимальной нозологией для построения скрининговой ML-системы "
        "по следующим причинам:")
    reasons = [
        ("Измеримые, клинически валидированные предикторы",
         "глюкоза натощак, ИМТ, артериальное давление, возраст, семейный анамнез — "
         "все они рутинно измеряются в первичном звене здравоохранения."),
        ("Наличие качественных датасетов",
         "PIMA Indians Diabetes Database (NIDDK, 1988), NHANES, UK Biobank."),
        ("Высокая практическая ценность раннего выявления",
         "есть доказанные профилактические вмешательства, включая программы ИОЖ "
         "и фармакологическую профилактику."),
        ("Масштаб рынка",
         "страховые компании, корпоративные велнес-программы, поликлиники первичного "
         "звена, телемедицинские платформы, аптечные сети."),
    ]
    for title_r, desc_r in reasons:
        p = doc.add_paragraph(style="List Bullet")
        run_t = p.add_run(f"{title_r}: ")
        run_t.bold = True
        p.add_run(desc_r)

    # ── 2. Архитектура системы ─────────────────────────────────────────────
    _heading(doc, "2. Архитектура системы", 1)

    _para(doc, "2.1 Структура компонентов", bold=True, size_pt=12)
    _para(doc,
        "DiabetesAI построен как монолитное веб-приложение на фреймворке Streamlit "
        "(Python). Система состоит из трёх логических слоёв:")

    layers = [
        ("Слой данных (Data Layer)",
         "Загрузка датасета PIMA из открытого источника (GitHub / UCI ML Repository) "
         "с автоматическим резервированием на синтетические данные при отсутствии "
         "доступа к сети."),
        ("Слой модели (Model Layer)",
         "Обучение и сохранение ML-модели (GradientBoostingClassifier), включая "
         "предобработку данных (импутация, нормализация) и вычисление метрик."),
        ("Слой представления (UI Layer)",
         "Streamlit-интерфейс: форма ввода данных пациента, интерактивные графики "
         "(Plotly), стратификация риска, персонализированные рекомендации."),
    ]
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = "Table Grid"
    _table_header_row(tbl, ["Слой", "Описание"])
    for lname, ldesc in layers:
        row = tbl.add_row()
        row.cells[0].text = lname
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[1].text = ldesc
    doc.add_paragraph()

    _para(doc, "2.2 Технологический стек", bold=True, size_pt=12)
    tech = [
        ["Python 3.11+", "Основной язык разработки"],
        ["Streamlit ≥ 1.32", "Веб-фреймворк для UI (Python-native)"],
        ["scikit-learn ≥ 1.3", "ML: пайплайн, импутация, масштабирование, GBM"],
        ["Pandas / NumPy", "Работа с данными"],
        ["Plotly ≥ 5.18", "Интерактивные графики (gauge, bar chart)"],
        ["python-docx", "Генерация технической документации (Word)"],
        ["python-pptx", "Генерация продающей презентации (PowerPoint)"],
        ["Joblib", "Кэширование обученной модели"],
    ]
    tbl2 = doc.add_table(rows=1, cols=2)
    tbl2.style = "Table Grid"
    _table_header_row(tbl2, ["Компонент", "Назначение"])
    for tech_row in tech:
        row = tbl2.add_row()
        for i, val in enumerate(tech_row):
            row.cells[i].text = val
    doc.add_paragraph()

    # ── 3. Источник данных и предобработка ────────────────────────────────
    _heading(doc, "3. Источник данных и предобработка", 1)

    _para(doc, "3.1 Описание датасета PIMA Indians Diabetes", bold=True, size_pt=12)
    _para(doc,
        "Датасет собран Национальным институтом диабета (NIDDK, National Institutes of "
        "Health, USA) в 1988 году в рамках исследования популяции индейцев племени "
        "Пима (штат Аризона, США). Субъекты: женщины индейского происхождения в возрасте "
        "≥ 21 года. Диагноз СД2 верифицировался по критериям ВОЗ того времени "
        "(глюкоза ≥ 200 мг/дл при ПГТТ или ≥ 126 мг/дл натощак).")

    tbl3 = doc.add_table(rows=1, cols=4)
    tbl3.style = "Table Grid"
    _table_header_row(tbl3, ["Признак", "Тип", "Диапазон", "Клиническое значение"])
    features_desc = [
        ["Pregnancies",              "Целое",    "0 – 17",     "Гестационный диабет в анамнезе"],
        ["Glucose",                  "Числовой", "44 – 199",   "Концентрация глюкозы плазмы натощак (мг/дл)"],
        ["BloodPressure",            "Числовой", "24 – 122",   "Диастолическое АД (мм рт.ст.)"],
        ["SkinThickness",            "Числовой", "7 – 99",     "Кожная складка трицепса (мм) — суррогат жира"],
        ["Insulin",                  "Числовой", "14 – 846",   "2-часовой сывороточный инсулин (мкЕд/мл)"],
        ["BMI",                      "Числовой", "18.2 – 67.1","Индекс массы тела (кг/м²)"],
        ["DiabetesPedigreeFunction", "Числовой", "0.08 – 2.42","Генетическая нагрузка (ДПФ Smithа)"],
        ["Age",                      "Целое",    "21 – 81",    "Возраст (лет)"],
        ["Outcome",                  "Бинарный", "0 / 1",      "Таргет: 0 = нет диабета, 1 = диабет"],
    ]
    for fd in features_desc:
        row = tbl3.add_row()
        for i, v in enumerate(fd):
            row.cells[i].text = v
    doc.add_paragraph()

    _para(doc, "3.2 Предобработка данных", bold=True, size_pt=12)
    _para(doc,
        "В датасете PIMA биологически нулевые значения (глюкоза = 0, давление = 0, "
        "ИМТ = 0) являются артефактами — пропущенными данными, закодированными нулём. "
        "Для устранения этого эффекта применяется следующий пайплайн:")
    steps = [
        "Замена нулей на NaN в признаках Glucose, BloodPressure, SkinThickness, Insulin, BMI.",
        "Медианная импутация (SimpleImputer, strategy='median') — сохраняет "
        "устойчивость к выбросам по сравнению с mean-импутацией.",
        "Стандартизация признаков (StandardScaler, z-score) — обязательна для корректной "
        "работы регуляризации и градиентных методов.",
    ]
    for s in steps:
        p = doc.add_paragraph(style="List Number")
        p.add_run(s)
    doc.add_paragraph()

    _para(doc,
        "Класс дисбаланс: 500 примеров (65%) — класс 0, 268 примеров (35%) — класс 1. "
        "Дисбаланс учитывается моделью через настройку параметра subsample и "
        "метрики на кросс-валидации.")

    # ── 4. ML-модель ────────────────────────────────────────────────────────
    _heading(doc, "4. Машинное обучение: модель и валидация", 1)

    _para(doc, "4.1 Выбор алгоритма", bold=True, size_pt=12)
    _para(doc,
        "Для задачи бинарной классификации выбран алгоритм "
        "Gradient Boosting Classifier (GBC) — ансамблевый метод, последовательно "
        "строящий слабые деревья решений с целью минимизации функции потерь "
        "(логарифмическая потеря). Преимущества перед альтернативами:")

    comparison = [
        ["Алгоритм", "Accuracy (PIMA)", "AUC-ROC", "Интерпретируемость", "Примечание"],
        ["Logistic Regression",  "~76%", "~0.82", "Высокая",  "Базовый бенчмарк"],
        ["Random Forest",        "~78%", "~0.83", "Средняя",  "Параллельный ансамбль"],
        ["Gradient Boosting ✓",  "~80%", "~0.84", "Средняя",  "Выбран: баланс точности и надёжности"],
        ["XGBoost",              "~81%", "~0.85", "Средняя",  "Выше GBC, но внешняя зависимость"],
        ["SVM (RBF)",            "~77%", "~0.82", "Низкая",   "Не даёт вероятность"],
    ]
    tbl4 = doc.add_table(rows=1, cols=5)
    tbl4.style = "Table Grid"
    _table_header_row(tbl4, comparison[0])
    for comp_row in comparison[1:]:
        row = tbl4.add_row()
        for i, v in enumerate(comp_row):
            run = row.cells[i].paragraphs[0].add_run(v)
            if "✓" in v:
                run.bold = True
                run.font.color.rgb = SECONDARY
    doc.add_paragraph()

    _para(doc, "4.2 Гиперпараметры модели", bold=True, size_pt=12)
    params = [
        ["n_estimators",  "200",  "Число деревьев; >200 даёт незначительный прирост"],
        ["learning_rate", "0.08", "Консервативная скорость обучения снижает переобучение"],
        ["max_depth",     "4",    "Глубина дерева; 3–5 оптимально для PIMA"],
        ["subsample",     "0.8",  "Стохастическое субвыборка — регуляризация"],
        ["random_state",  "42",   "Воспроизводимость результатов"],
    ]
    tbl5 = doc.add_table(rows=1, cols=3)
    tbl5.style = "Table Grid"
    _table_header_row(tbl5, ["Параметр", "Значение", "Обоснование"])
    for p_row in params:
        row = tbl5.add_row()
        for i, v in enumerate(p_row):
            row.cells[i].text = v
    doc.add_paragraph()

    _para(doc, "4.3 Стратегия валидации и метрики", bold=True, size_pt=12)
    _para(doc,
        "Применяется стратифицированная 5-кратная кросс-валидация (Stratified K-Fold, k=5) "
        "с сохранением пропорций классов в каждом фолде. Финальная модель обучается "
        "на всём датасете и используется для инференса.")

    metrics_table = [
        ["Метрика", "Значение (CV, mean ± std)", "Клиническая интерпретация"],
        ["Accuracy",  "~79–80% ± 3%", "Доля правильно классифицированных случаев"],
        ["AUC-ROC",   "~0.83–0.84",   "Способность различать классы; 0.8+ — хорошая дискриминация"],
        ["F1-Score",  "~0.70–0.72",   "Баланс Precision и Recall для класса «диабет»"],
        ["Sensitivity","~72–75%",     "Доля выявленных больных (Recall для класса 1)"],
        ["Specificity","~82–85%",     "Доля корректно определённых здоровых"],
    ]
    tbl6 = doc.add_table(rows=1, cols=3)
    tbl6.style = "Table Grid"
    _table_header_row(tbl6, metrics_table[0])
    for m_row in metrics_table[1:]:
        row = tbl6.add_row()
        for i, v in enumerate(m_row):
            row.cells[i].text = v
    doc.add_paragraph()

    _para(doc,
        "Примечание: приведённые метрики соответствуют результатам на датасете PIMA и "
        "согласуются с публикациями (Kavakiotis et al., 2017; Khanam & Foo, 2021). "
        "Реальная клиническая чувствительность системы на внешних когортах требует "
        "отдельного исследования.")

    # ── 5. Функциональность ─────────────────────────────────────────────────
    _heading(doc, "5. Функциональность интерфейса", 1)

    _para(doc, "5.1 Входные данные пациента", bold=True, size_pt=12)
    inputs = [
        ("Возраст", "Слайдер", "21–85 лет"),
        ("Рост и вес (→ ИМТ)", "Числовые поля", "Автоматический расчёт ИМТ"),
        ("Глюкоза натощак", "Числовое поле", "мг/дл; рекомендация ввода"),
        ("Диастолическое давление", "Слайдер", "40–130 мм рт.ст."),
        ("Инсулин 2-часовой", "Необязательное поле", "мкЕд/мл; 0 = заменяется медианой"),
        ("Кожная складка трицепса", "Необязательное поле", "мм; 0 = заменяется медианой"),
        ("Семейный анамнез", "Выпадающий список", "6 уровней → ДПФ"),
        ("Кол-во беременностей", "Слайдер", "0–17; для женщин"),
    ]
    tbl7 = doc.add_table(rows=1, cols=3)
    tbl7.style = "Table Grid"
    _table_header_row(tbl7, ["Параметр", "Элемент UI", "Диапазон / Примечание"])
    for inp in inputs:
        row = tbl7.add_row()
        for i, v in enumerate(inp):
            row.cells[i].text = v
    doc.add_paragraph()

    _para(doc, "5.2 Результаты скрининга", bold=True, size_pt=12)
    outputs = [
        "Вероятность СД2 (0–100%) — отображается на интерактивном циферблате (Plotly Gauge).",
        "Уровень риска: НИЗКИЙ (<30%) / УМЕРЕННЫЙ (30–60%) / ВЫСОКИЙ (>60%) — цветовая карточка.",
        "Индивидуальный анализ факторов: горизонтальная диаграмма вклада каждого признака.",
        "Персонализированные рекомендации: 5–7 клинически обоснованных действий по уровню риска.",
    ]
    for o in outputs:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(o)

    _para(doc, "5.3 Вкладка «О модели»", bold=True, size_pt=12)
    _para(doc,
        "Содержит: метрики кросс-валидации (Accuracy, AUC-ROC, F1), глобальную диаграмму "
        "важности признаков, таблицу методологии.")

    # ── 6. Ограничения и соответствие требованиям ───────────────────────────
    _heading(doc, "6. Ограничения и соответствие регуляторным требованиям", 1)

    _para(doc, "6.1 Ограничения модели", bold=True, size_pt=12)
    limitations = [
        "Датасет PIMA: выборка женщин индейского происхождения ≥ 21 года (768 записей). "
        "Обобщение на другие популяции требует повторной валидации.",
        "ДПФ не является стандартным клиническим показателем; в системе используется "
        "приближённое значение на основе анамнеза.",
        "Отсутствует динамическое наблюдение (longitudinal data): одномоментный скрининг, "
        "не учитывающий изменение показателей во времени.",
        "Модель не учитывает этнический фон, курение, приём лекарств.",
    ]
    for lim in limitations:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(lim)

    _para(doc, "6.2 Требования для перехода в продуктовое использование", bold=True, size_pt=12)
    prod_reqs = [
        "Клиническая валидация на проспективной когорте целевой популяции (ретроспективное "
        "исследование + проспективный пилот).",
        "Аудит модели на предмет дискриминации по полу, возрасту, этническому фону.",
        "Для РФ: регистрация как медицинское изделие (СМД/РМИС), согласование с Росздравнадзором.",
        "Для ЕС: соответствие требованиям EU AI Act (класс риска «высокий»), CE-marking.",
        "Обеспечение безопасности данных: шифрование, анонимизация, ГОСТ Р 57580.1.",
        "Версионирование модели и мониторинг дрейфа (model drift monitoring).",
    ]
    for rq in prod_reqs:
        p = doc.add_paragraph(style="List Number")
        p.add_run(rq)

    # ── 7. Инструкция по запуску ─────────────────────────────────────────────
    _heading(doc, "7. Инструкция по установке и запуску", 1)

    _para(doc, "7.1 Требования к окружению", bold=True, size_pt=12)
    _para(doc, "Python 3.11 или выше. Поддерживаемые ОС: macOS, Linux, Windows.")

    _para(doc, "7.2 Установка зависимостей", bold=True, size_pt=12)
    code_block = doc.add_paragraph()
    code_block.paragraph_format.left_indent = Inches(0.5)
    code_run = code_block.add_run(
        "# 1. Клонировать или распаковать проект\n"
        "cd diabetes-risk-predictor\n\n"
        "# 2. Создать виртуальное окружение\n"
        "python -m venv .venv\n"
        "source .venv/bin/activate  # Windows: .venv\\Scripts\\activate\n\n"
        "# 3. Установить зависимости\n"
        "pip install -r requirements.txt\n\n"
        "# 4. Запустить приложение\n"
        "streamlit run app.py\n\n"
        "# 5. Сгенерировать документы\n"
        "python docs/generate_word.py\n"
        "python docs/generate_pptx.py"
    )
    code_run.font.name = "Courier New"
    code_run.font.size = Pt(9)
    code_run.font.color.rgb = RGBColor(0x1B, 0x4F, 0x8C)

    _para(doc, "7.3 Первый запуск", bold=True, size_pt=12)
    _para(doc,
        "При первом запуске система автоматически пытается загрузить датасет PIMA из "
        "открытого репозитория (jbrownlee/Datasets на GitHub). При отсутствии "
        "интернет-соединения используются синтетические данные с идентичными "
        "статистическими характеристиками. Обучение модели занимает ~2–5 секунд. "
        "Результат кэшируется на сессию.")

    # ── 8. Список литературы ────────────────────────────────────────────────
    _heading(doc, "8. Список источников", 1)

    references = [
        "IDF Diabetes Atlas, 10th Edition. International Diabetes Federation, 2021. "
        "www.diabetesatlas.org",
        "Smith J.W., Everhart J.E., Dickson W.C., Knowler W.C., Johannes R.S. "
        "Using the ADAP Learning Algorithm to Forecast the Onset of Diabetes Mellitus. "
        "Proceedings of SCAMC, 1988, pp. 261–265.",
        "Knowler W.C. et al. Reduction in the incidence of type 2 diabetes with lifestyle "
        "intervention or metformin. N Engl J Med. 2002; 346:393-403.",
        "Kavakiotis I. et al. Machine Learning and Data Mining Methods in Diabetes Research. "
        "Computational and Structural Biotechnology Journal. 2017; 15:104–116.",
        "American Diabetes Association. Standards of Care in Diabetes — 2024. "
        "Diabetes Care. 2024; 47(Suppl. 1).",
        "Heikes K.E. et al. Diabetes Risk Calculator: A Simple Tool for Detecting Undiagnosed "
        "Diabetes and Pre-diabetes. Diabetes Care. 2008; 31(5):1040–1045.",
        "WHO. Global report on diabetes. World Health Organization, 2016.",
    ]
    for i, ref in enumerate(references, 1):
        p = doc.add_paragraph()
        p.add_run(f"[{i}] ").bold = True
        p.add_run(ref)

    return doc


def main():
    doc = build_document()
    output_path = Path(__file__).parent / "DiabetesAI_Technical_Document.docx"
    doc.save(str(output_path))
    print(f"✅ Документ сохранён: {output_path}")


if __name__ == "__main__":
    main()
