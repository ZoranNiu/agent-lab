import json
import os
from fastapi import FastAPI
from pydantic import BaseModel, Field
from src.utils import logger
import httpx
import asyncio
from fastapi.responses import StreamingResponse
import time
from src.llm import call_llm,API_KEY
from src.tools import TOOLS, TOOL_FUNCS
app = FastAPI()
# API_KEY = os.getenv("DEMO_API_KEY", "未配置")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    temperature: float = Field(default=0.7, ge=0, le=2)


@app.get("/health")
def health():
    return {"status": "ok", "api_key_configured": bool(API_KEY)}

@app.get("/quote")
async def quote():
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get("https://v1.hitokoto.cn/?encode=text")
            resp.raise_for_status()
        logger.info("quote 耗时 %.0f 毫秒", (time.perf_counter() - start) * 1000)
        return {"quote": resp.text}
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        logger.error("quote 接口失败: %s", e)
        return {"quote": "接口暂时不可用"}



@app.post("/chat")
async def chat(req: ChatRequest):
    messages = [
                {"role": "system", "content": "你是一个简洁的助手, 需要实时数据时调用工具。"},
                {"role": "user", "content": req.message},
            ]
    async with httpx.AsyncClient(timeout=30) as client:
        data = await call_llm(
            client,
            messages,
            tools=TOOLS
        )
        msg = data["choices"][0]["message"]
        print("模型第一次返回", msg)

        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            print("最终结果：", msg["content"])
            return {"reply": msg["content"]}

        messages.append(msg)
        try:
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
        except (TypeError, ValueError) as e:
            logger.error("调用工具失败: %s", e)
            return {"error": "调用工具失败"}

        data = await call_llm(client, messages, tools=TOOLS)
        print("最终回答:", data["choices"][0]["message"]["content"])
        return {"reply": data["choices"][0]["message"]["content"]}





@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    async def gen():
        logger.info("stream 请求 message长度: %d", len(req.message))
        payload = {
            "model": "deepseek-flash",
            "messages": [
                {"role": "system", "content": "你是一个简洁的助手。"},
                {"role": "user", "content": req.message},
            ],
            "thinking": {"type": "disabled"},
            "stream": True,
            "max_tokens": 500,
        }

        headers = {"Authorization": f"Bearer {API_KEY}"}
        async with httpx.AsyncClient(timeout=60) as client:
            async with client.stream(
                "POST", "https://api.deepseek.com/chat/completions",
                json=payload, headers=headers,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    chunk = line[6:]
                    if chunk == "[DONE]":
                        break
                    delta = json.loads(chunk)["choices"][0].get("delta", {}).get("content")
                    if delta:
                        yield f"data: {json.dumps({'delta': delta}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"


    return StreamingResponse(gen(), media_type="text/event-stream")





