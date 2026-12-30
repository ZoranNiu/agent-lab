import asyncio
import json

import httpx

from src.llm import call_llm
from src.tools import TOOLS, TOOL_FUNCS
from src.utils import logger


async def main() -> None:
    messages = [
        {"role": "system", "content": "你是一个简洁的助手，需要实时数据时调用工具。"},
        {"role": "user", "content": "用一句话解释什么是RAG"},
    ]

    async with httpx.AsyncClient(timeout=30) as client:
        data = await call_llm(client, messages, tools=TOOLS)
        msg = data["choices"][0]["message"]
        print("模型第一次返回", msg)

        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            print("最终结果:", msg["content"])
            return


        messages.append(msg)
        for call in tool_calls:
            name = call["function"]["name"]
            args = json.loads(call["function"]["arguments"])

            logger.info("执行工具 %s 参数 %s", name, args)
            result = TOOL_FUNCS[name](**args)
            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(result, ensure_ascii=False)
            })

        data = await call_llm(client, messages, tools=TOOLS)
        print("最终回答:", data["choices"][0]["message"]["content"])



if __name__ == "__main__":
    asyncio.run(main())