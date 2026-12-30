import asyncio
import os
import time

import httpx
from dotenv import load_dotenv

from src.utils import logger

load_dotenv()  # 从 .env 读密钥，不写死在代码里，防止提交 Git 时泄露
API_KEY = os.getenv("DEEPSEEK_API_KEY")
BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-flash"

async def call_llm(
        client: httpx.AsyncClient,
        messages: list[dict],
        *,
        json_mode: bool = False,
        max_tokens: int = 300,
        tools: list[dict] | None = None,
) -> dict:
    if not API_KEY:
        raise RuntimeError("缺少 DEEPSEEK_API_KEY，先检查 .env")
    payload = {
        "model": MODEL,
        "messages": messages,
        "thinking": {"type": "disabled"},
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    if json_mode:
        # JSON 模式只保证输出像 JSON，字段对不对还要靠 Pydantic 校验兜底
        payload["response_format"] = {"type": "json_object"}
    if tools:
        payload["tools"] = tools
    headers = {"Authorization": f"Bearer {API_KEY}"}
    for attempt in range(3):
        start = time.perf_counter()
        try:
            resp = await client.post(
                f"{BASE_URL}/chat/completions", json=payload, headers=headers
            )
            # 限流/服务器临时故障才重试，退避等待 1 秒、2 秒；401/402 等配置错误重试没用
            if resp.status_code in (429, 500, 502, 503) and attempt < 2:
                    logger.warning("模型接口 %s，第 %s 次重试", resp.status_code, attempt + 1)
                    await asyncio.sleep(2**attempt)
                    continue
            resp.raise_for_status()
            data = resp.json()
            # 记录耗时和 token 用量，方便算成本、查慢请求
            logger.info(
                "llm ok %.0fms usage=%s",
                (time.perf_counter() - start) * 1000,
                data.get("usage"),
            )
            return data
        except (httpx.TimeoutException, httpx.TransportError):
            if attempt ==2:
                raise
            await asyncio.sleep(2 ** attempt)
    raise RuntimeError("重试后仍失败")
