import asyncio
import time


async def fake_call(name: str, seconds: float) -> str:
    await asyncio.sleep(seconds)
    return f"{name} 完成"


async def main() -> None:
    start = time.perf_counter()
    results = await asyncio.gather(
        fake_call("A", 1), fake_call("B", 1), fake_call("C", 1)
    )
    print(results, f"总耗时{time.perf_counter() - start:.1f}秒")

asyncio.run(main())