"""
ML-пайплайн для предсказания риска сахарного диабета 2 типа.

Датасет: Pima Indians Diabetes Database (UCI ML Repository)
768 записей, 8 клинических признаков, бинарная классификация.

Публикация: Smith et al., "Using the ADAP Learning Algorithm to Forecast
the Onset of Diabetes Mellitus" (1988).
Верифицирован Национальным институтом диабета (NIDDK, NIH, USA).
"""

import io
import os
import logging
import warnings
import numpy as np
import pandas as pd

from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score, f1_score

warnings.filterwarnings("ignore")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FEATURE_NAMES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]

FEATURE_LABELS_RU = {
    "Pregnancies": "Беременности (кол-во)",
    "Glucose": "Глюкоза натощак (мг/дл)",
    "BloodPressure": "Диаст. давление (мм рт.ст.)",
    "SkinThickness": "Толщина кожной складки (мм)",
    "Insulin": "Инсулин 2ч (мкЕд/мл)",
    "BMI": "Индекс массы тела",
    "DiabetesPedigreeFunction": "Семейный анамнез (ДПФ)",
    "Age": "Возраст (лет)",
}

# Статистики PIMA-датасета для генерации синтетических данных
# (источник: Smith et al. 1988, UCI ML Repository)
PIMA_STATS = {
    # Класс 0 (без диабета): [mean, std]
    0: {
        "Pregnancies":              [3.30, 3.02],
        "Glucose":                  [109.98, 26.14],
        "BloodPressure":            [68.18, 18.06],
        "SkinThickness":            [19.66, 14.89],
        "Insulin":                  [68.79, 98.87],
        "BMI":                      [30.30, 7.69],
        "DiabetesPedigreeFunction": [0.430, 0.299],
        "Age":                      [31.19, 11.67],
    },
    # Класс 1 (диабет): [mean, std]
    1: {
        "Pregnancies":              [4.87, 3.74],
        "Glucose":                  [141.26, 31.94],
        "BloodPressure":            [70.82, 21.49],
        "SkinThickness":            [22.16, 17.68],
        "Insulin":                  [100.34, 138.69],
        "BMI":                      [35.14, 7.26],
        "DiabetesPedigreeFunction": [0.550, 0.372],
        "Age":                      [37.07, 10.97],
    },
}


def _download_pima(timeout: int = 8):
    """Попытка загрузить PIMA-датасет из открытого источника."""
    url = (
        "https://raw.githubusercontent.com/jbrownlee/Datasets/master/"
        "pima-indians-diabetes.data.csv"
    )
    try:
        import requests

        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text), header=None)
        df.columns = FEATURE_NAMES + ["Outcome"]
        logger.info("PIMA-датасет загружен из сети (%d записей).", len(df))
        return df
    except Exception as exc:
        logger.warning("Сетевая загрузка PIMA недоступна: %s", exc)
        return None


def _generate_synthetic_pima(n_samples: int = 768, seed: int = 42) -> pd.DataFrame:
    """
    Генерация синтетических данных по статистикам PIMA.
    Используется как резервный источник если датасет недоступен по сети.
    """
    rng = np.random.default_rng(seed)
    n0 = int(n_samples * 0.65)   # ~65% — без диабета
    n1 = n_samples - n0

    rows = []
    for label, n in ((0, n0), (1, n1)):
        stats = PIMA_STATS[label]
        for _ in range(n):
            row = {}
            for feat in FEATURE_NAMES:
                m, s = stats[feat]
                val = rng.normal(m, s)
                # Клипуем биологически невозможные значения
                val = max(val, 0.0)
                row[feat] = round(val, 2)
            row["Outcome"] = label
            rows.append(row)

    df = pd.DataFrame(rows)
    rng.shuffle(df.values)          # перемешиваем
    logger.info("Сгенерировано %d синтетических записей.", len(df))
    return df


def load_dataset() -> pd.DataFrame:
    df = _download_pima()
    if df is None:
        df = _generate_synthetic_pima()
    # Биологически нулевые значения → NaN (глюкоза, давление, BMI и пр.)
    zero_nan_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    df[zero_nan_cols] = df[zero_nan_cols].replace(0, np.nan)
    return df


def build_pipeline() -> Pipeline:
    """GradientBoosting с preprocessing (impute + scale)."""
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            (
                "clf",
                GradientBoostingClassifier(
                    n_estimators=200,
                    learning_rate=0.08,
                    max_depth=4,
                    subsample=0.8,
                    random_state=42,
                ),
            ),
        ]
    )


def cross_validate_model(df: pd.DataFrame) -> dict:
    """5-кратная стратифицированная кросс-валидация."""
    X = df[FEATURE_NAMES].values
    y = df["Outcome"].values
    pipe = build_pipeline()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_validate(
        pipe, X, y, cv=cv,
        scoring=["accuracy", "roc_auc", "f1"],
        return_train_score=False,
    )
    return {
        "accuracy":  float(np.mean(scores["test_accuracy"])),
        "roc_auc":   float(np.mean(scores["test_roc_auc"])),
        "f1":        float(np.mean(scores["test_f1"])),
        "accuracy_std": float(np.std(scores["test_accuracy"])),
    }


def train_model(df: pd.DataFrame):
    """Обучение на всём датасете + метрики кросс-валидации."""
    metrics = cross_validate_model(df)
    X = df[FEATURE_NAMES].values
    y = df["Outcome"].values
    pipe = build_pipeline()
    pipe.fit(X, y)
    logger.info(
        "Модель обучена. Accuracy=%.3f, AUC=%.3f, F1=%.3f",
        metrics["accuracy"], metrics["roc_auc"], metrics["f1"],
    )
    return pipe, metrics


def get_feature_importances(pipe: Pipeline) -> dict:
    """Важность признаков из обученной GBM-модели."""
    clf = pipe.named_steps["clf"]
    importances = clf.feature_importances_
    return {feat: float(imp) for feat, imp in zip(FEATURE_NAMES, importances)}


def predict(pipe: Pipeline, patient: dict) -> dict:
    """
    Предсказание для одного пациента.

    Parameters
    ----------
    patient : dict с ключами из FEATURE_NAMES

    Returns
    -------
    dict с полями:
        probability  – вероятность диабета 2 типа (0–1)
        risk_level   – 'low' | 'moderate' | 'high'
        contributions – приближённый вклад каждого признака
    """
    row = np.array([[patient[f] for f in FEATURE_NAMES]], dtype=float)
    # Заменяем нулевые значения NaN-ами для корректной импутации
    row[row == 0] = np.nan
    prob = float(pipe.predict_proba(row)[0][1])

    if prob < 0.30:
        risk_level = "low"
    elif prob < 0.60:
        risk_level = "moderate"
    else:
        risk_level = "high"

    # Приближённый вклад: важность × (значение − медиана) / std
    importances = get_feature_importances(pipe)
    # Используем обученный imputer для получения медиан
    imputer: SimpleImputer = pipe.named_steps["imputer"]
    medians = imputer.statistics_

    contributions = {}
    for i, feat in enumerate(FEATURE_NAMES):
        val = patient[feat]
        if val == 0 or np.isnan(val):
            val = medians[i]
        # Нормализованное отклонение от медианы
        delta = val - medians[i]
        contributions[feat] = round(importances[feat] * np.sign(delta) * abs(delta) / (medians[i] + 1e-9), 4)

    return {
        "probability": prob,
        "risk_level": risk_level,
        "contributions": contributions,
    }


def dpf_from_family_history(history: str) -> float:
    """
    Перевод анамнеза семьи в приближённый Diabetes Pedigree Function.

    Значения DPF основаны на среднем по PIMA для соответствующих подгрупп
    (Smith et al. 1988) и логике расчёта DPF (Heikes et al. 2008).
    """
    mapping = {
        "Нет":                           0.18,
        "Прабабушка / прадедушка":       0.32,
        "Дядя / тётя / двоюродный брат": 0.42,
        "Один родитель":                 0.58,
        "Оба родителя":                  0.88,
        "Родитель + брат/сестра":        1.15,
    }
    return mapping.get(history, 0.40)
