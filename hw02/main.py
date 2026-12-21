import os
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field


class Question(BaseModel):
    query: str = Field(pattern=r"\S")


class Answer(BaseModel):
    answer: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    for name in ("API_KEY", "BASE_URL", "MODEL"):
        if not os.getenv(name, "").strip():
            raise RuntimeError(f"Не задана переменная окружения {name}")

    app.state.model = os.environ["MODEL"]
    async with httpx.AsyncClient(
        base_url=os.environ["BASE_URL"].rstrip("/") + "/",
        headers={"Authorization": f"Bearer {os.environ['API_KEY']}"},
        timeout=httpx.Timeout(120, connect=10),
    ) as client:
        app.state.client = client
        yield


app = FastAPI(title="LLM Proxy", lifespan=lifespan)


@app.post("/ask")
async def ask(question: Question, request: Request) -> Answer:
    state = request.app.state
    try:
        response = await state.client.post(
            "chat/completions",
            json={
                "model": state.model,
                "messages": [{"role": "user", "content": question.query}],
            },
        )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Модель не ответила вовремя") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(502, "Ошибка при обращении к модели") from exc

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise HTTPException(502, "Некорректный ответ модели") from exc
    if not isinstance(content, str) or not content.strip():
        raise HTTPException(502, "Модель не вернула текст")
    return Answer(answer=content)
