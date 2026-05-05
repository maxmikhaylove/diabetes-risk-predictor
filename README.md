# 🩺 DiabetesAI — Скрининг риска сахарного диабета 2 типа

Прототип системы ИИ-скрининга для оценки вероятности сахарного диабета 2 типа
на основе клинических и антропометрических показателей.

## Быстрый старт

```bash
# 1. Перейти в директорию проекта
cd diabetes-risk-predictor

# 2. Установить зависимости
pip3 install -r requirements.txt

# 3. Запустить веб-приложение
~/Library/Python/3.9/bin/streamlit run app.py

# 4. Сгенерировать документы
python3 docs/generate_word.py     # → docs/DiabetesAI_Technical_Document.docx
python3 docs/generate_pptx.py     # → docs/DiabetesAI_Sales_Presentation.pptx
```

## Структура проекта

```
diabetes-risk-predictor/
├── app.py                              # Streamlit веб-приложение
├── requirements.txt                    # Зависимости
├── model/
│   ├── __init__.py
│   └── pipeline.py                     # ML-пайплайн (загрузка, обучение, предсказание)
└── docs/
    ├── generate_word.py                # Генератор техдокументации (Word)
    ├── generate_pptx.py                # Генератор презентации (PowerPoint)
    ├── DiabetesAI_Technical_Document.docx
    └── DiabetesAI_Sales_Presentation.pptx
```

## Технические характеристики

| Параметр | Значение |
|---|---|
| Алгоритм | Gradient Boosting Classifier |
| Датасет | PIMA Indians Diabetes, 768 записей |
| Accuracy (5-fold CV) | ~75% |
| AUC-ROC (5-fold CV) | ~0.82 |
| Предобработка | Median imputation + StandardScaler |

## Важное замечание

> **Прототип.** Не предназначен для постановки клинического диагноза.
> Для продуктового применения требуется клиническая валидация и регуляторное согласование.
