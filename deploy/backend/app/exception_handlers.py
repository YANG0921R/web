import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from .exceptions import AppException, NotFoundError, ValidationError, FileTooLargeError, FileTypeError

logger = logging.getLogger(__name__)


async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': True,
            'error_code': type(exc).__name__,
            'message': exc.message,
            'detail': exc.message,
            'status_code': exc.status_code,
        },
    )


async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f'Unhandled exception: {type(exc).__name__}: {exc}', exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            'error': True,
            'error_code': 'InternalError',
            'message': '服务器内部错误',
            'detail': '服务器内部错误',
            'status_code': 500,
        },
    )


def register_exception_handlers(app):
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(NotFoundError, app_exception_handler)
    app.add_exception_handler(ValidationError, app_exception_handler)
    app.add_exception_handler(FileTooLargeError, app_exception_handler)
    app.add_exception_handler(FileTypeError, app_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
