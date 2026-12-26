# ДЗ № 3 · RAG на LangChain

[Ноутбук с результатами](medical_rag.ipynb) можно просмотреть на GitHub.
Для повторного запуска нужны Python 3.12 и интернет при первой загрузке
[датасета](https://huggingface.co/datasets/nextdppr/russian-medical-10k),
[модели эмбеддингов](https://huggingface.co/deepvk/USER-base) и
[генератора](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).
Qdrant работает в оперативной памяти. При перезапуске ядра индекс строится заново.

В PowerShell из корня репозитория выполните команды для Windows с NVIDIA.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r hw03/requirements.txt
.\.venv\Scripts\python.exe -m ipykernel install --user --name rtk-hw03 --display-name "Python (RTK hw03)"
```

Откройте ноутбук в VS Code или Jupyter, выберите ядро `Python (RTK hw03)`
и выполните ячейки сверху вниз. Для своего запроса вызовите `ask("текст вопроса")`.
В результате доступны ответ в `answer` и исходные документы в `context`.

Медицинские примеры служат для проверки поиска и генерации текста.
Совпадение с ответом из набора данных не подтверждает клиническую достоверность.
