import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from .config import SERVER_HOST, SERVER_PORT, UPLOAD_DIR, CORS_ORIGINS, LOG_LEVEL
from .database import init_db
from .api.routes import router as api_router
from .exception_handlers import register_exception_handlers
from .middleware import RequestLogMiddleware

logging.basicConfig(level=getattr(logging, LOG_LEVEL.upper(), logging.INFO), force=True)

app = FastAPI(
    title='收题本 API',
    description='智能题目收集系统后端 API',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.add_middleware(RequestLogMiddleware)

os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount('/uploads', StaticFiles(directory=UPLOAD_DIR), name='uploads')

app.include_router(api_router, prefix='/api')

register_exception_handlers(app)


@app.on_event('startup')
def on_startup():
    init_db()


@app.get('/api/health')
def health_check():
    return {'status': 'ok', 'version': '1.0.0'}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('app.main:app', host=SERVER_HOST, port=SERVER_PORT, reload=True)
