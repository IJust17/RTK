# RTK · Домашнее задание № 2

Микросервис на FastAPI принимает вопрос через `POST /ask`, отправляет его
в OpenAI-совместимый API Chat Completions и возвращает текст первого ответа.
Исходный код и тесты находятся в [hw02](hw02). Все команды выполняются
из корня репозитория.

## Запуск в Docker Desktop

Скопируйте [шаблон](hw02/.env.example) в `.env`. В PowerShell выполните

```powershell
Copy-Item hw02/.env.example .env
```

Для подключения к своему серверу укажите в `.env` три значения.

| Переменная | Значение |
| --- | --- |
| `BASE_URL` | Базовый URL API, например `https://api.openai.com/v1`. Путь `/chat/completions` сервис добавит сам. |
| `API_KEY` | Ключ доступа к серверу. Для локального сервера без авторизации можно оставить `not-needed`. |
| `MODEL` | Идентификатор модели на сервере. |

Если готового сервера нет, оставьте значения из шаблона и запустите
тестовую модель Qwen в отдельном контейнере. При первом запуске
llama.cpp скачает модель. Дождитесь сообщения `model loaded`.

```sh
docker run -d --rm --name rtk-hw02-model -p 127.0.0.1:8000:8000 ghcr.io/ggml-org/llama.cpp:server -hf Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M --alias qwen --host 0.0.0.0 --port 8000 -c 2048 -n 128 -t 4 --api-key not-needed
docker logs rtk-hw02-model
```

В Docker Desktop адрес `host.docker.internal` из шаблона позволяет
контейнеру обратиться к порту 8000 на компьютере.

Соберите и запустите микросервис.

```sh
docker build -t rtk-hw02 .
docker run --rm --name rtk-hw02-api -p 5555:5555 --env-file .env rtk-hw02
```

## Проверка

В другом терминале выполните запрос (в PowerShell 7 используйте `curl.exe`).

```sh
curl -X POST http://localhost:5555/ask -H 'Content-Type: application/json' -d '{"query": "почему трава зелёная"}'
```

Пример ответа с кодом `200 OK` (текст зависит от модели)

```json
{"answer": "Зелёный цвет траве придаёт хлорофилл."}
```

Если поле `query` отсутствует, пустое или содержит только пробелы, сервис
вернёт `422`. При ошибке сервера модели или некорректном ответе вернётся
`502`, при превышении времени ожидания — `504`.

Автотесты можно запустить после сборки образа без ключа и сервера модели.

```sh
docker run --rm -v "${PWD}/hw02/test_main.py:/app/test_main.py:ro" rtk-hw02 python -m unittest -v
```

Для остановки сервиса нажмите Ctrl+C. Если запускали тестовую модель,
остановите её командой `docker stop rtk-hw02-model`.
