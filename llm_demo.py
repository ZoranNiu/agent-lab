import asyncio
import httpx
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from src.llm import call_llm
from src.utils import logger

class LabelResult(BaseModel):
    category: Literal["幻觉", "遗漏", "属性错误", "无问题"]
    reason: str
    confidence: float = Field(ge=0, le=1)


async def classify(client: httpx.AsyncClient, caption: str) -> LabelResult:
    data = await call_llm(
        client,
        [
            {
                "role": "system",
                "content":(
                    "你是数据标注质检员。只输出 JSON，不要解释，格式示例："
                    '{"category":"幻觉","reason":"图中没有猫","confidence":0.9}。'
                    "category 只能是 幻觉、遗漏、属性错误、无问题 之一。"
                ),
            },
            {"role": "user", "content": f"图片内容：一只狗在草地上。Caption：{caption}"},
        ],
        json_mode=True
    )
    raw = data["choices"][0]["message"]["content"]
    try:
        return LabelResult.model_validate_json(raw)
    except ValidationError:
        logger.error("模型 JSON 校验失败: %s", raw)
        return LabelResult(category="无问题", reason="校验失败，待人工复核",confidence=0)


async def main() -> None:
    async with httpx.AsyncClient(timeout=30) as client:
        data = await call_llm(
            client,
            [
                {"role": "system", "content": "你是一个简洁的助手。"},
                {"role": "user", "content": "用一句话解释什么是 RAG。"},
            ]
        )
        print(data["choices"][0]["message"]["content"])
        print("usage:", data.get("usage"))
        result = await classify(client, "一只猫在草地上奔跑")
        print(result)
        history = [
            {"role": "system", "content": "你是一个简洁的助手。"},
            {"role": "user", "content": "我叫牛作轮，记住我的名字。"},
        ]
        data2 = await call_llm(client, history)
        reply = data2["choices"][0]["message"]["content"]
        history.append({"role": "assistant", "content": reply})
        history.append({"role": "user", "content": "我叫什么名字？"})
        data = await call_llm(client, history)
        print(data["choices"][0]["message"]["content"])

if __name__ == "__main__":
    asyncio.run(main())