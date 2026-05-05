"""
DiabetesAI — система ИИ-скрининга сахарного диабета 2 типа.

Авторы: proof-of-concept на основе PIMA Indians Diabetes Database (UCI ML Repository).
Для медицинского применения требуется клиническая валидация.
"""

import sys
import os

# ── Авто-перезапуск: если файл запущен как «python3 app.py»,
#    автоматически перезапускает себя через «streamlit run app.py».
#    Env-переменная _STREAMLIT_CTX=1 используется как страховка от рекурсии.
if os.environ.get("_STREAMLIT_CTX") != "1":
    import shutil as _shutil

    def _find_streamlit():
        # 1. PATH
        found = _shutil.which("streamlit")
        if found:
            return found
        # 2. User site-bin (pip install --user кладёт сюда)
        for candidate in [
            os.path.expanduser("~/Library/Python/3.14/bin/streamlit"),
            os.path.expanduser("~/Library/Python/3.12/bin/streamlit"),
            os.path.expanduser("~/Library/Python/3.11/bin/streamlit"),
            os.path.expanduser("~/Library/Python/3.9/bin/streamlit"),
            # рядом с текущим интерпретатором (venv / conda)
            os.path.join(os.path.dirname(sys.executable), "streamlit"),
        ]:
            if os.path.isfile(candidate):
                return candidate
        return None

    _st_bin = _find_streamlit()
    if _st_bin:
        _env = {**os.environ, "_STREAMLIT_CTX": "1"}
        _script = os.path.abspath(__file__)
        print(f"\n🩺  DiabetesAI: перезапуск через streamlit run\n"
              f"    {_st_bin} run {_script}\n"
              f"    Откройте браузер: http://localhost:8501\n")
        os.execve(_st_bin, [_st_bin, "run", _script], _env)
    else:
        print(
            "\n❌  streamlit не найден.\n"
            "    Установите командой:\n"
            "    pip install streamlit\n"
        )
        sys.exit(1)

sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from model.pipeline import (
    FEATURE_LABELS_RU,
    FEATURE_NAMES,
    dpf_from_family_history,
    get_feature_importances,
    load_dataset,
    predict,
    train_model,
)


# ──────────────────────────────────────────────────────────────────────────────
# Конфигурация страницы
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DiabetesAI — Скрининг диабета 2 типа",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────────────────
# CSS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
    /* Основная цветовая схема */
    :root {
        --primary:   #1B4F8C;
        --secondary: #2980B9;
        --success:   #27AE60;
        --warning:   #F39C12;
        --danger:    #C0392B;
        --light-bg:  #F0F4F8;
        --text:      #2C3E50;
    }

    /* Шапка */
    .app-header {
        background: linear-gradient(135deg, #1B4F8C 0%, #2980B9 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .app-header h1 { margin: 0; font-size: 2rem; font-weight: 700; }
    .app-header p  { margin: 0.3rem 0 0; opacity: 0.85; font-size: 1rem; }

    /* Карточки результата */
    .risk-card {
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        color: white;
        font-weight: 700;
    }
    .risk-low      { background: linear-gradient(135deg, #27AE60, #2ECC71); }
    .risk-moderate { background: linear-gradient(135deg, #E67E22, #F39C12); }
    .risk-high     { background: linear-gradient(135deg, #C0392B, #E74C3C); }

    /* Блоки рекомендаций */
    .rec-box {
        background: #F0F4F8;
        border-left: 4px solid #1B4F8C;
        padding: 0.9rem 1.2rem;
        border-radius: 6px;
        margin: 0.5rem 0;
        font-size: 0.92rem;
        color: #2C3E50;
    }

    /* Плашка disclaimer */
    .disclaimer {
        background: #FFF3CD;
        border: 1px solid #FFEAA7;
        border-radius: 8px;
        padding: 0.8rem 1.1rem;
        font-size: 0.82rem;
        color: #7D6608;
        margin-top: 1rem;
    }

    /* Метрики модели */
    .metric-box {
        background: white;
        border: 1px solid #D6E0EA;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .metric-box .metric-val { font-size: 1.9rem; font-weight: 700; color: #1B4F8C; }
    .metric-box .metric-lbl { font-size: 0.82rem; color: #7F8C8D; margin-top: 0.2rem; }

    /* Боковая панель */
    section[data-testid="stSidebar"] { background: #F7F9FB; }

    /* Скрываем Streamlit-footer */
    footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────────────────────────────────────
# Загрузка / обучение модели (кэширование на сессию)
# ──────────────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Загрузка данных и обучение модели…")
def get_trained_model():
    df = load_dataset()
    pipe, metrics = train_model(df)
    return pipe, metrics


pipe, metrics = get_trained_model()

# ──────────────────────────────────────────────────────────────────────────────
# Шапка
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="app-header">
  <h1>🩺 DiabetesAI</h1>
  <p>Система ИИ-скрининга риска <strong>Сахарного диабета 2 типа</strong> &nbsp;·&nbsp;
     Модель: Gradient Boosting &nbsp;·&nbsp; Датасет: PIMA Indians Diabetes (UCI ML)</p>
</div>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────────
# Боковая панель — параметры пациента
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 👤 Параметры пациента")
    st.caption("Заполните поля и нажмите **«Рассчитать риск»**")

    age = st.slider("Возраст (лет)", 21, 85, 40)

    st.markdown("#### Антропометрия")
    col_h, col_w = st.columns(2)
    with col_h:
        height_cm = st.number_input("Рост (см)", 140, 210, 170)
    with col_w:
        weight_kg = st.number_input("Вес (кг)", 40, 200, 75)
    bmi = round(weight_kg / (height_cm / 100) ** 2, 1)
    st.info(f"ИМТ: **{bmi}** кг/м²")

    st.markdown("#### Клинические показатели")
    glucose = st.number_input(
        "Глюкоза натощак (мг/дл)",
        min_value=60,
        max_value=300,
        value=110,
        help="Норма: 70–99 мг/дл. Для перевода из ммоль/л умножьте на 18.",
    )
    bp = st.slider(
        "Диастол. давление (мм рт.ст.)",
        min_value=40,
        max_value=130,
        value=75,
        help="Диастолическое (нижнее) артериальное давление.",
    )
    insulin = st.number_input(
        "Инсулин 2-часовой (мкЕд/мл) — необязательно",
        min_value=0,
        max_value=900,
        value=0,
        help="0 = нет данных; будет заменено медианой по датасету.",
    )
    skin = st.number_input(
        "Кожная складка трицепса (мм) — необязательно",
        min_value=0,
        max_value=99,
        value=0,
        help="0 = нет данных; будет заменено медианой по датасету.",
    )

    st.markdown("#### Семейный анамнез")
    family_history = st.selectbox(
        "Диабет у родственников",
        [
            "Нет",
            "Прабабушка / прадедушка",
            "Дядя / тётя / двоюродный брат",
            "Один родитель",
            "Оба родителя",
            "Родитель + брат/сестра",
        ],
    )
    dpf = dpf_from_family_history(family_history)

    pregnancies = st.slider(
        "Кол-во беременностей (для женщин)",
        min_value=0,
        max_value=17,
        value=0,
    )

    st.markdown("---")
    run_btn = st.button("🔍 Рассчитать риск", width="stretch", type="primary")

# ──────────────────────────────────────────────────────────────────────────────
# Основная область — вкладки
# ──────────────────────────────────────────────────────────────────────────────
tab_predict, tab_model, tab_about = st.tabs(
    ["📊 Результат скрининга", "🤖 О модели", "ℹ️ О проекте"]
)

# ─── Вкладка «Результат» ─────────────────────────────────────────────────────
with tab_predict:
    if not run_btn:
        st.markdown(
            """
            <div style="text-align:center; padding:3rem 0; color:#95a5a6;">
                <div style="font-size:3.5rem;">👈</div>
                <div style="font-size:1.1rem; margin-top:0.5rem;">
                    Заполните данные пациента и нажмите <strong>«Рассчитать риск»</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        patient = {
            "Pregnancies":              pregnancies,
            "Glucose":                  glucose,
            "BloodPressure":            bp,
            "SkinThickness":            skin,
            "Insulin":                  insulin,
            "BMI":                      bmi,
            "DiabetesPedigreeFunction": dpf,
            "Age":                      age,
        }

        result = predict(pipe, patient)
        prob = result["probability"]
        risk_level = result["risk_level"]
        contributions = result["contributions"]

        # Метка риска
        risk_labels = {
            "low":      ("НИЗКИЙ РИСК",      "risk-low",      "✅"),
            "moderate": ("УМЕРЕННЫЙ РИСК",   "risk-moderate", "⚠️"),
            "high":     ("ВЫСОКИЙ РИСК",     "risk-high",     "🚨"),
        }
        label, css_class, icon = risk_labels[risk_level]

        # Макет: гаудж + карточка риска
        col_gauge, col_card = st.columns([1.6, 1], gap="large")

        with col_gauge:
            # Цвет стрелки в зависимости от риска
            bar_color = {"low": "#27AE60", "moderate": "#E67E22", "high": "#C0392B"}[
                risk_level
            ]
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=round(prob * 100, 1),
                    number={"suffix": "%", "font": {"size": 42, "color": bar_color}},
                    title={
                        "text": "Вероятность СД 2 типа",
                        "font": {"size": 17, "color": "#2C3E50"},
                    },
                    gauge={
                        "axis": {
                            "range": [0, 100],
                            "tickwidth": 1,
                            "tickcolor": "#BDC3C7",
                        },
                        "bar": {"color": bar_color, "thickness": 0.22},
                        "bgcolor": "white",
                        "borderwidth": 0,
                        "steps": [
                            {"range": [0, 30],  "color": "#D5F5E3"},
                            {"range": [30, 60], "color": "#FDEBD0"},
                            {"range": [60, 100],"color": "#FADBD8"},
                        ],
                        "threshold": {
                            "line": {"color": "#1B4F8C", "width": 3},
                            "thickness": 0.78,
                            "value": prob * 100,
                        },
                    },
                )
            )
            fig_gauge.update_layout(
                height=280,
                margin=dict(t=40, b=10, l=20, r=20),
                paper_bgcolor="white",
            )
            st.plotly_chart(fig_gauge, width="stretch")

        with col_card:
            st.markdown(
                f"""
                <div class="risk-card {css_class}" style="margin-top:2rem; font-size:1.2rem;">
                    {icon}<br>{label}
                </div>
                <div style="margin-top:1rem; font-size:0.9rem; color:#7F8C8D; text-align:center;">
                    Вероятность: <strong>{prob*100:.1f}%</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # Ключевые факторы риска для данного пациента
        st.markdown("#### 📌 Ключевые факторы для данного пациента")

        # Сортируем вклад: сначала увеличивающие риск
        sorted_contribs = sorted(
            contributions.items(), key=lambda x: x[1], reverse=True
        )
        feat_labels = [FEATURE_LABELS_RU[f] for f, _ in sorted_contribs]
        feat_vals = [v for _, v in sorted_contribs]
        feat_colors = ["#E74C3C" if v > 0 else "#27AE60" for v in feat_vals]

        fig_bar = go.Figure(
            go.Bar(
                x=feat_vals,
                y=feat_labels,
                orientation="h",
                marker_color=feat_colors,
                text=[f"{v:+.3f}" for v in feat_vals],
                textposition="outside",
            )
        )
        fig_bar.update_layout(
            height=320,
            margin=dict(t=10, b=10, l=10, r=60),
            xaxis_title="Вклад в риск (красный ↑ повышает, зелёный ↓ снижает)",
            yaxis=dict(autorange="reversed"),
            paper_bgcolor="white",
            plot_bgcolor="#F7F9FB",
            font=dict(color="#2C3E50"),
        )
        st.plotly_chart(fig_bar, width="stretch")

        # Рекомендации
        st.markdown("---")
        st.markdown("#### 💡 Персонализированные рекомендации")

        recs = {
            "low": [
                "Плановый осмотр терапевта 1 раз в год.",
                "Контроль гликемии натощак 1 раз в год (норма: < 100 мг/дл).",
                "Поддерживать ИМТ < 25 кг/м²; при избытке веса — снизить на 5–7%.",
                "Физическая активность ≥ 150 мин/нед. умеренной интенсивности.",
                "Рацион с низким гликемическим индексом; ограничить рафинированные углеводы.",
            ],
            "moderate": [
                "Обратиться к терапевту / эндокринологу — сдать HbA1c и ПГТТ.",
                "Повторная проверка уровня глюкозы натощак через 3 месяца.",
                "Снизить вес на ≥ 5–7% при ИМТ > 27 — доказанно снижает риск на 58% (DPP, 2002).",
                "Физическая активность: довести до 300 мин/нед., включить силовые тренировки.",
                "Диета: средиземноморская или DASH; ограничить сахар и насыщенные жиры.",
                "Контроль артериального давления и липидного профиля.",
            ],
            "high": [
                "❗ Срочная консультация эндокринолога.",
                "Развёрнутая метаболическая панель: HbA1c, ПГТТ 75г, инсулин натощак, С-пептид.",
                "Оценка сердечно-сосудистого риска (липидный профиль, ЭКГ).",
                "Осмотр глазного дна (риск ранней диабетической ретинопатии).",
                "Совместно с врачом рассмотреть программу интенсивного изменения образа жизни.",
                "Обсудить с врачом фармакологическую профилактику (метформин по показаниям, ADA 2024).",
                "Мониторинг АД; целевые значения < 130/80 мм рт.ст.",
            ],
        }

        for rec in recs[risk_level]:
            st.markdown(f'<div class="rec-box">{rec}</div>', unsafe_allow_html=True)

        st.markdown(
            """
            <div class="disclaimer">
                ⚠️ <strong>Важно:</strong> данный инструмент предназначен
                <em>исключительно для скрининга</em> и не является медицинским диагнозом.
                Результат не заменяет очную консультацию врача и лабораторную диагностику.
                AUC модели ~0.82 на PIMA-датасете; реальная точность варьирует в зависимости от
                популяции и полноты данных.
            </div>
            """,
            unsafe_allow_html=True,
        )

# ─── Вкладка «О модели» ──────────────────────────────────────────────────────
with tab_model:
    st.markdown("### 🤖 Характеристики ML-модели")

    # Метрики
    m_cols = st.columns(3)
    metric_data = [
        (f"{metrics['accuracy']*100:.1f}%", "Accuracy (5-fold CV)"),
        (f"{metrics['roc_auc']:.3f}", "AUC-ROC (5-fold CV)"),
        (f"{metrics['f1']:.3f}", "F1-Score (5-fold CV)"),
    ]
    for col, (val, lbl) in zip(m_cols, metric_data):
        with col:
            st.markdown(
                f"""
                <div class="metric-box">
                    <div class="metric-val">{val}</div>
                    <div class="metric-lbl">{lbl}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("#### Важность признаков (глобальная, по датасету)")

    importances = get_feature_importances(pipe)
    sorted_imp = sorted(importances.items(), key=lambda x: x[1])
    labels_imp = [FEATURE_LABELS_RU[f] for f, _ in sorted_imp]
    vals_imp = [v for _, v in sorted_imp]

    fig_imp = go.Figure(
        go.Bar(
            x=vals_imp,
            y=labels_imp,
            orientation="h",
            marker=dict(
                color=vals_imp,
                colorscale=[
                    [0,   "#D6EAF8"],
                    [0.5, "#2980B9"],
                    [1,   "#1B4F8C"],
                ],
                showscale=False,
            ),
            text=[f"{v:.3f}" for v in vals_imp],
            textposition="outside",
        )
    )
    fig_imp.update_layout(
        height=340,
        margin=dict(t=10, b=10, l=10, r=60),
        xaxis_title="Важность признака (Feature Importance, GBM)",
        paper_bgcolor="white",
        plot_bgcolor="#F7F9FB",
        font=dict(color="#2C3E50"),
    )
    st.plotly_chart(fig_imp, width="stretch")

    st.markdown(
        """
        #### Методология
        | Параметр | Значение |
        |---|---|
        | Алгоритм | Gradient Boosting Classifier (scikit-learn) |
        | Деревья (n_estimators) | 200 |
        | Скорость обучения | 0.08 |
        | Глубина дерева | 4 |
        | Субвыборка | 0.8 |
        | Предобработка | Median Imputation → StandardScaler |
        | Валидация | Stratified 5-Fold Cross-Validation |
        | Датасет | PIMA Indians Diabetes (768 записей, 8 признаков) |
        | Источник датасета | UCI ML Repository / Smith et al. 1988 |
        """
    )

# ─── Вкладка «О проекте» ────────────────────────────────────────────────────
with tab_about:
    st.markdown(
        """
        ### О проекте DiabetesAI

        **DiabetesAI** — прототип системы поддержки принятия клинических решений (CDSS)
        для скрининга риска сахарного диабета 2 типа.

        #### Выбор нозологии
        Сахарный диабет 2 типа (СД2) выбран по следующим критериям:
        - **Масштаб**: 537 млн больных в мире (2021, IDF Atlas), прогноз — 783 млн к 2045 г.
        - **50% не знают о болезни**: по данным ВОЗ, половина пациентов с СД2 не диагностированы.
        - **Предотвратимость**: программа изменения образа жизни снижает риск прогрессии
          предиабета в СД2 на 58% (NIDDK Diabetes Prevention Program, NEJM 2002).
        - **Доступные предикторы**: базовые лабораторные и клинические показатели, доступные
          в первичном звене здравоохранения.
        - **Рыночный спрос**: страховые компании, корпоративные программы здоровья, поликлиники.

        #### Датасет
        **Pima Indians Diabetes Database** (UCI ML Repository):
        - 768 записей, 8 клинических признаков, 35% позитивных случаев.
        - Собран NIDDK (National Institute of Diabetes and Digestive and Kidney Diseases, NIH).
        - Исследование: Smith J.W. et al., "Using the ADAP Learning Algorithm to Forecast
          the Onset of Diabetes Mellitus", Proceedings of SCAMC, 1988.

        #### Ключевые предикторы
        По результатам модели наибольший вклад в риск вносят:
        1. **Глюкоза натощак** — сильнейший одиночный предиктор (AUC ~0.78 отдельно)
        2. **ИМТ** — каждая единица ИМТ > 25 повышает риск СД2 на ~4%
        3. **Возраст** — риск нелинейно растёт после 40 лет
        4. **Семейный анамнез** (ДПФ) — оценивает генетическую нагрузку

        #### Ограничения
        - Датасет PIMA — выборка женщин индейского происхождения ≥ 21 года.
          Применение к другим популяциям требует повторной валидации.
        - Для продуктового использования необходима клиническая валидация
          в целевой популяции и регуляторное согласование (ФМБА/Минздрав для РФ,
          CE/FDA для международного рынка).

        ---
        *Версия: 1.0.0-prototype · 2025 · Разработано как демонстрационный прототип*
        """
    )
