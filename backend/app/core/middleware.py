import time
from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.logging import logger

async def log_requests_middleware(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
        process_time = round((time.time() - start_time) * 1000, 2)
        logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} ({process_time} ms)")
        return response
    except Exception as exc:
        logger.error(f"Ошибка при обработке {request.method} {request.url.path}: {exc}")
        return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})
