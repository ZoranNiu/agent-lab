import httpx
from src.utils import safe_divide, logger
import asyncio
# print(safe_divide(10, 2))
# print(safe_divide(10, 0))

async def fetch_quote(client: httpx.AsyncClient) -> str:
    try:
        resp = await client.get("https://v1.hitokoto.cn/?encode=text")
        resp.raise_for_status()
        logger.info("API 返回；%s", resp.text)
        return resp.text
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        logger.error("请求失败; %s", e)
        return "接口暂时不可用"

async def main_async() -> None:
    async with httpx.AsyncClient(timeout=5) as client:
        quotes = await asyncio.gather(
            fetch_quote(client), fetch_quote(client), fetch_quote(client)
        )
    for q in quotes:
        print(q)

if __name__ == "__main__":
    asyncio.run(main_async())