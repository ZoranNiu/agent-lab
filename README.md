# agent-lab

Agent 应用开发学习项目，逐步长成数据标注/评测规则知识库问答（RAG）+ 多 Agent 协同 Data Agent。

## 技术栈

Python 3.12、FastAPI、httpx、Pydantic

## 运行

​```bash
pip install -r requirements.txt
uvicorn app:app --reload
​```

启动后打开 http://127.0.0.1:8000/docs 调试接口。

## 接口列表

- GET /health 健康检查
- GET /quote 异步调用一言 API，带耗时日志和失败兜底
- POST /chat 真调 DeepSeek 大模型，Pydantic 参数校验
- POST /chat/stream 真流式输出（SSE），逐块转发模型生成内容

## 进度

- 2026-12-27 阶段1第1天：项目结构、日志/异常、httpx、FastAPI 第一个接口
- 2026-12-28 阶段1第2天：异步 httpx、FastAPI 流式输出 SSE
- 2026-12-29 阶段1第3天：大模型 API、结构化 JSON、真流式
- 2026-12-30 阶段1第4天：工具调用，/chat 能查AQI/天气