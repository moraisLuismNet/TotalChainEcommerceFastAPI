from typing import Any, Dict, Optional

import httpx


class ExternalServiceClient:
    def __init__(self, base_url: str, headers: Optional[Dict[str, str]] = None, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.headers = headers or {}
        self.timeout = timeout

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=self.timeout)

    @staticmethod
    def _flatten_form(data: Dict[str, Any]) -> Dict[str, str]:
        items: Dict[str, str] = {}

        def walk(value: Any, key: str) -> None:
            if isinstance(value, dict):
                for inner_key, inner_value in value.items():
                    walk(inner_value, f"{key}[{inner_key}]" if key else inner_key)
            elif isinstance(value, (list, tuple)):
                for index, inner_value in enumerate(value):
                    walk(inner_value, f"{key}[{index}]")
            else:
                items[key] = str(value)

        walk(data, "")
        return items

    async def get(self, endpoint: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, Any]] = None) -> httpx.Response:
        async with self._client() as client:
            return await client.get(
                f"{self.base_url}{endpoint}",
                headers={**self.headers, **(headers or {})},
                params=params,
            )

    async def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, form: bool = False) -> httpx.Response:
        async with self._client() as client:
            return await client.post(
                f"{self.base_url}{endpoint}",
                data=self._flatten_form(data) if form else None,
                json=None if form else data,
                headers={**self.headers, **(headers or {})},
            )