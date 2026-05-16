import os
import warnings
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_URL = os.getenv('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "data", "questions.db")}')
OCR_LANGUAGE = os.getenv('OCR_LANGUAGE', 'chi_sim+eng')
UPLOAD_DIR = os.getenv('UPLOAD_DIR', os.path.join(BASE_DIR, 'uploads'))
SERVER_HOST = os.getenv('SERVER_HOST', '0.0.0.0')
SERVER_PORT = int(os.getenv('SERVER_PORT', '8000'))
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173,http://localhost:3000,http://localhost:5174').split(',')
MAX_UPLOAD_SIZE_MB = int(os.getenv('MAX_UPLOAD_SIZE_MB', '10'))
ALLOWED_UPLOAD_TYPES = os.getenv('ALLOWED_UPLOAD_TYPES', 'image/jpeg,image/png,image/webp').split(',')

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '2000'))
OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))

IFLYTEK_APP_ID = os.getenv('IFLYTEK_APP_ID', '')
IFLYTEK_API_SECRET = os.getenv('IFLYTEK_API_SECRET', '')
IFLYTEK_API_KEY = os.getenv('IFLYTEK_API_KEY', '')
IFLYTEK_API_URL = os.getenv('IFLYTEK_API_URL', 'https://api.xf-yun.com/v1/private/sf8e6aca1')

# 配置验证：启动时检查关键配置
if not OPENAI_API_KEY:
    warnings.warn(
        'OPENAI_API_KEY 未配置！AI 相关功能（智能解析、题目评价、学习分析等）将不可用。'
        '请复制 .env.example 为 .env 并填入有效的 API Key。'
    )

if not os.getenv('IFLYTEK_APP_ID') or not os.getenv('IFLYTEK_API_SECRET'):
    warnings.warn(
        '讯飞 OCR API 未配置！OCR 识别功能将不可用。请配置讯飞 OCR 参数。'
    )
