def get_aqi(city: str) -> dict:
    fake = {"北京": 337, "上海": 85, "广州": 62}
    return {"city": city, "aqi": fake.get(city, 100)}

def get_weather(city: str) -> dict:
    return {"city": city, "temp_c": 1, "condition": "晴"}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_aqi",
            "description": "查询指定城市的实时空气质量指数AQI，用户问空气质量、雾霾、适不适合户外运动时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名，如北京"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的实时天气和温度，用户问天气、冷不冷、穿什么时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名，如北京"},
                },
                "required": ["city"],
            },
        },
    },
]

# 派工单上的名字 -> 真正要执行的函数
TOOL_FUNCS = {"get_aqi": get_aqi, "get_weather": get_weather}