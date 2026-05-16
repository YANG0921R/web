import asyncio
import base64
import hashlib
import hmac
import json
import logging
import os
from datetime import datetime, timezone
from typing import Optional

import aiohttp
import requests
from PIL import Image

from ..config import IFLYTEK_APP_ID, IFLYTEK_API_SECRET, IFLYTEK_API_KEY, IFLYTEK_API_URL

logger = logging.getLogger(__name__)

_MAX_IMAGE_SIZE = 4 * 1024 * 1024  # 4MB


def _compress_image(image_path: str) -> str:
    file_size = os.path.getsize(image_path)
    if file_size <= _MAX_IMAGE_SIZE:
        return image_path

    with Image.open(image_path) as img:
        ext = image_path.lower().split('.')[-1]
        if ext in ('jpg', 'jpeg'):
            fmt = 'JPEG'
        elif ext == 'png':
            fmt = 'PNG'
        else:
            fmt = 'JPEG'

        w, h = img.size
        while True:
            ratio = min(1.0, (_MAX_IMAGE_SIZE / max(file_size, 1)) ** 0.5)
            new_w = int(w * ratio)
            new_h = int(h * ratio)
            img = img.resize((new_w, new_h), Image.LANCZOS)
            compressed_path = image_path + '.compressed'
            img.save(compressed_path, format=fmt, quality=85, optimize=True)
            compressed_size = os.path.getsize(compressed_path)
            if compressed_size <= _MAX_IMAGE_SIZE:
                return compressed_path
            file_size = compressed_size
            w, h = img.size

    return image_path


def _cleanup_compressed(image_path: str):
    compressed = image_path + '.compressed'
    if os.path.exists(compressed):
        try:
            os.remove(compressed)
        except Exception:
            pass


def _build_signature(date: str) -> str:
    host = "api.xf-yun.com"
    request_line = "POST /v1/private/sf8e6aca1 HTTP/1.1"
    signature_origin = f"host: {host}\ndate: {date}\n{request_line}"
    signature_sha = hmac.new(
        IFLYTEK_API_SECRET.encode('utf-8'),
        signature_origin.encode('utf-8'),
        hashlib.sha256
    ).digest()
    signature = base64.b64encode(signature_sha).decode('utf-8')
    return signature


def _build_authorization(date: str, signature: str) -> str:
    authorization_origin = (
        f'api_key="{IFLYTEK_API_KEY}", '
        f'algorithm="hmac-sha256", '
        f'headers="host date request-line", '
        f'signature="{signature}"'
    )
    return base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')


def _get_rfc1123_date() -> str:
    return datetime.now(timezone.utc).strftime('%a, %d %b %Y %H:%M:%S GMT')


def _get_image_encoding(image_path: str) -> str:
    ext = image_path.lower().split('.')[-1]
    if ext in ('jpg', 'jpeg'):
        return 'jpg'
    elif ext == 'png':
        return 'png'
    elif ext == 'bmp':
        return 'bmp'
    return 'jpg'


def iflytek_ocr_recognize_sync(image_path: str) -> Optional[str]:
    if not IFLYTEK_APP_ID or not IFLYTEK_API_SECRET or not IFLYTEK_API_KEY:
        logger.warning('iFLYTEK OCR not configured')
        return None

    image_path = _compress_image(image_path)

    try:
        date = _get_rfc1123_date()
        signature = _build_signature(date)
        authorization = _build_authorization(date, signature)

        url = f"{IFLYTEK_API_URL}?authorization={authorization}&host=api.xf-yun.com&date={date}"

        with open(image_path, 'rb') as f:
            image_data = f.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')

        encoding = _get_image_encoding(image_path)

        payload = {
            "header": {
                "app_id": IFLYTEK_APP_ID,
                "status": 3
            },
            "parameter": {
                "sf8e6aca1": {
                    "category": "ch_en_public_cloud",
                    "result": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            },
            "payload": {
                "sf8e6aca1_data_1": {
                    "encoding": encoding,
                    "status": 3,
                    "image": image_base64
                }
            }
        }

        try:
            resp = requests.post(url, json=payload, timeout=30)
            if resp.status_code != 200:
                logger.error(f'iFLYTEK OCR HTTP {resp.status_code}: {resp.text[:200]}')
                return None

            result = resp.json()
            code = result.get('header', {}).get('code', -1)
            if code != 0:
                logger.error(f'iFLYTEK OCR API error: code={code}, msg={result.get("header", {}).get("message", "")}')
                return None

            text_encoded = result.get('payload', {}).get('result', {}).get('text', '')
            if not text_encoded:
                logger.warning('iFLYTEK OCR returned empty text')
                return None

            text_decoded = base64.b64decode(text_encoded).decode('utf-8')
            ocr_data = json.loads(text_decoded)

            lines_text = []
            for page in ocr_data.get('pages', []):
                for line in page.get('lines', []):
                    words = []
                    for word in line.get('words', []):
                        words.append(word.get('content', ''))
                    if words:
                        lines_text.append(''.join(words))

            result_text = '\n'.join(lines_text)
            logger.info(f'iFLYTEK OCR success: {len(result_text)} chars, {len(lines_text)} lines')
            return result_text

        except requests.exceptions.Timeout:
            logger.error('iFLYTEK OCR request timed out')
            return None
        except Exception as e:
            logger.error(f'iFLYTEK OCR request failed: {e}')
            return None
    finally:
        _cleanup_compressed(image_path)


async def iflytek_ocr_recognize_async(image_path: str) -> Optional[str]:
    if not IFLYTEK_APP_ID or not IFLYTEK_API_SECRET or not IFLYTEK_API_KEY:
        logger.warning('iFLYTEK OCR not configured')
        return None

    image_path = _compress_image(image_path)

    try:
        date = _get_rfc1123_date()
        signature = _build_signature(date)
        authorization = _build_authorization(date, signature)

        url = f"{IFLYTEK_API_URL}?authorization={authorization}&host=api.xf-yun.com&date={date}"

        with open(image_path, 'rb') as f:
            image_data = f.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')

        encoding = _get_image_encoding(image_path)

        payload = {
            "header": {
                "app_id": IFLYTEK_APP_ID,
                "status": 3
            },
            "parameter": {
                "sf8e6aca1": {
                    "category": "ch_en_public_cloud",
                    "result": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            },
            "payload": {
                "sf8e6aca1_data_1": {
                    "encoding": encoding,
                    "status": 3,
                    "image": image_base64
                }
            }
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                    if resp.status != 200:
                        text = await resp.text()
                        logger.error(f'iFLYTEK OCR HTTP {resp.status}: {text[:200]}')
                        return None

                    result = await resp.json()
                    code = result.get('header', {}).get('code', -1)
                    if code != 0:
                        logger.error(f'iFLYTEK OCR API error: code={code}, msg={result.get("header", {}).get("message", "")}')
                        return None

                    text_encoded = result.get('payload', {}).get('result', {}).get('text', '')
                    if not text_encoded:
                        logger.warning('iFLYTEK OCR returned empty text')
                        return None

                    text_decoded = base64.b64decode(text_encoded).decode('utf-8')
                    ocr_data = json.loads(text_decoded)

                    lines_text = []
                    for page in ocr_data.get('pages', []):
                        for line in page.get('lines', []):
                            words = []
                            for word in line.get('words', []):
                                words.append(word.get('content', ''))
                            if words:
                                lines_text.append(''.join(words))

                    result_text = '\n'.join(lines_text)
                    logger.info(f'iFLYTEK OCR async success: {len(result_text)} chars, {len(lines_text)} lines')
                    return result_text

        except asyncio.TimeoutError:
            logger.error('iFLYTEK OCR async request timed out')
            return None
        except Exception as e:
            logger.error(f'iFLYTEK OCR async request failed: {e}')
            return None
    finally:
        _cleanup_compressed(image_path)