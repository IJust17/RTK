import json
import os
import unittest
from unittest.mock import patch

import httpx

from main import app, lifespan


class AskTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.enterContext(patch.dict(os.environ, {
            "BASE_URL": "http://model.test/v1/",
            "API_KEY": "test-key",
            "MODEL": "qwen",
        }))
        self.send = self.enterContext(
            patch.object(httpx.AsyncHTTPTransport, "handle_async_request")
        )
        await self.enterAsyncContext(lifespan(app))
        self.api = await self.enterAsyncContext(httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://service"
        ))

    async def test_proxy(self):
        query = "Почему трава зелёная?"
        answer = "Из-за хлорофилла."
        self.send.return_value = httpx.Response(
            200, json={"choices": [{"message": {"content": answer}}]}
        )
        response = await self.api.post("/ask", json={"query": query})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": answer})

        self.send.assert_awaited_once()
        request = self.send.await_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(str(request.url), "http://model.test/v1/chat/completions")
        self.assertEqual(request.headers["Authorization"], "Bearer test-key")
        self.assertEqual(json.loads(request.content), {
            "model": "qwen",
            "messages": [{"role": "user", "content": query}],
        })

    async def test_invalid_query(self):
        for body in ({}, {"query": 123}, {"query": "  "}):
            with self.subTest(body=body):
                response = await self.api.post("/ask", json=body)
                self.assertEqual(response.status_code, 422)
        self.send.assert_not_awaited()

    async def test_bad_gateway(self):
        for upstream in (
            httpx.Response(401, text="invalid key: test-key"),
            httpx.Response(200, text="invalid JSON"),
            httpx.Response(200, json={"choices": []}),
            httpx.Response(200, json={"choices": [{"message": {"content": None}}]}),
        ):
            with self.subTest(upstream=upstream):
                self.send.return_value = upstream
                response = await self.api.post("/ask", json={"query": "Привет"})
                self.assertEqual(response.status_code, 502)
                self.assertNotIn("test-key", response.text)

    async def test_timeout(self):
        self.send.side_effect = httpx.ReadTimeout("timeout")
        response = await self.api.post("/ask", json={"query": "Привет"})
        self.assertEqual(response.status_code, 504)
