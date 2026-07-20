"""
تسجيل معالِجات الأخطاء (Exception Handlers) على مستوى تطبيق FastAPI بالكامل.

كل استثناء من نوع CrewException بيتحول تلقائيًا لرد JSON منظم بدل ما
يطلع stack trace للمستخدم.
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from utils.exceptions import CrewException
from utils.logger import get_logger

logger = get_logger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CrewException)
    async def crew_exception_handler(request: Request, exc: CrewException):
        logger.error(
            "CrewException on %s %s -> %s", request.method, request.url.path, exc.message
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(
            "Validation error on %s %s -> %s", request.method, request.url.path, exc.errors()
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": "بيانات الطلب غير صالحة",
                "details": exc.errors(),
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(
            "Unhandled exception on %s %s", request.method, request.url.path
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": "حدث خطأ داخلي غير متوقع في الخادم."},
        )
