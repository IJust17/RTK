# ДЗ № 1 · BERT и IMDB

[Открыть ноутбук с сохранёнными выводами](imdb_bert.ipynb)

**Accuracy на тесте — 94,32%** (23 580 верных ответов из 25 000).
Это на 3,32 процентного пункта выше порога 91%.

Модель [bert-base-uncased](https://huggingface.co/google-bert/bert-base-uncased)
дообучается две эпохи на [IMDB](https://huggingface.co/datasets/stanfordnlp/imdb).
Из обучающей части выделены 22 500 примеров для обучения и 2 500 для валидации.
В каждой выборке поровну положительных и отрицательных отзывов.
Лучший чекпоинт выбирается по accuracy на валидации. Для итоговой оценки
используется весь официальный тестовый набор из 25 000 отзывов.

## Повторный запуск

Для Windows с Python 3.12 и видеокартой NVIDIA выполните команды
из корня репозитория в PowerShell. Если окружение уже подготовлено,
сразу выберите ядро в Jupyter.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r hw01/requirements.txt
.\.venv\Scripts\python.exe -m ipykernel install --user --name rtk-hw01 --display-name "Python (RTK hw01)"
```

Откройте `hw01/imdb_bert.ipynb` в Jupyter или VS Code, выберите ядро
`Python (RTK hw01)` и выполните ячейки по порядку. При первом запуске
понадобится интернет для загрузки датасета, модели, токенизатора и метрики.
Веса сохраняются в `checkpoints/` относительно рабочего каталога ноутбука.
В Git включены код и выводы ячеек. Кэш, окружение и обученные веса остаются локально.
