import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

def safe_divide(a: float, b:float) -> float | None:
    try:
        result = a / b
    except ZeroDivisionError:
        logger.warning("除数不能为 0: a=%s", a)
        return None
    logger.info("计算成功：%s / %s = %s", a, b, result)
    return result