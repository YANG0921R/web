import os
import uuid
import logging
from fastapi import UploadFile
from ..config import UPLOAD_DIR, MAX_UPLOAD_SIZE_MB, ALLOWED_UPLOAD_TYPES
from ..exceptions import FileTooLargeError, FileTypeError
from ..utils.ocr import (
    parse_question, _split_multiple_questions,
)
from .iflytek_ocr import iflytek_ocr_recognize_async
from .ai_service import AIService

logger = logging.getLogger(__name__)

_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
_HEIC_EXTENSIONS = {'.heic', '.heif'}


class OcrService:
    async def save_upload_file(self, file: UploadFile) -> str:
        content = await file.read()
        max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(content) > max_size:
            raise FileTooLargeError(MAX_UPLOAD_SIZE_MB)

        ext = os.path.splitext(file.filename or 'image.png')[1].lower() or '.png'

        if ext in _HEIC_EXTENSIONS:
            raise FileTypeError('不支持 HEIC/HEIF 格式，请使用 JPEG 或 PNG 格式的图片')

        if file.content_type:
            if file.content_type not in ALLOWED_UPLOAD_TYPES:
                if ext not in _IMAGE_EXTENSIONS:
                    raise FileTypeError(', '.join(ALLOWED_UPLOAD_TYPES))
        else:
            if ext not in _IMAGE_EXTENSIONS:
                raise FileTypeError(', '.join(ALLOWED_UPLOAD_TYPES))

        filename = f'{uuid.uuid4()}{ext}'
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, 'wb') as f:
            f.write(content)
        return filepath

    async def _ai_enhance_single(self, rule_result: dict) -> dict:
        merged = dict(rule_result)
        merged['question_type'] = 'single' if merged.get('options') else 'fill'

        ai_service = AIService()
        if ai_service.is_configured():
            q_text = f"{rule_result['stem']}\n" + "\n".join(rule_result['options']) if rule_result['options'] else rule_result['stem']
            if q_text.strip():
                try:
                    ai_parsed = await ai_service.parse_ocr_text(q_text)
                    if ai_parsed:
                        if ai_parsed.get('stem') and len(ai_parsed['stem']) >= len(rule_result.get('stem', '')):
                            merged['stem'] = ai_parsed['stem']
                        if ai_parsed.get('options') and len(ai_parsed['options']) >= len(rule_result.get('options', [])):
                            merged['options'] = ai_parsed['options']
                        if ai_parsed.get('answer'):
                            merged['answer'] = ai_parsed['answer']
                        if ai_parsed.get('explanation') and not rule_result.get('explanation'):
                            merged['explanation'] = ai_parsed['explanation']
                        if ai_parsed.get('question_type'):
                            merged['question_type'] = ai_parsed['question_type']
                except Exception:
                    pass

        return merged

    async def _ai_enhance_multi(self, result: dict) -> list:
        ai_enhanced = []
        ai_service = AIService()
        for idx, q in enumerate(result['questions']):
            merged = dict(q)
            raw_segment = result.get('raw_segments', [])
            raw_q_text = raw_segment[idx] if idx < len(raw_segment) else ''
            q_text_for_ai = raw_q_text if raw_q_text else (f"{q['stem']}\n" + "\n".join(q['options']) if q['options'] else q['stem'])
            if q_text_for_ai.strip() and ai_service.is_configured():
                try:
                    ai_parsed = await ai_service.parse_ocr_text(q_text_for_ai)
                    if ai_parsed:
                        if ai_parsed.get('stem') and len(ai_parsed['stem']) > len(merged.get('stem', '')):
                            merged['stem'] = ai_parsed['stem']
                        if ai_parsed.get('options') and len(ai_parsed['options']) >= len(merged.get('options', [])):
                            merged['options'] = ai_parsed['options']
                        if ai_parsed.get('answer') and not merged.get('answer'):
                            merged['answer'] = ai_parsed['answer']
                        if ai_parsed.get('explanation') and not merged.get('explanation'):
                            merged['explanation'] = ai_parsed['explanation']
                        if ai_parsed.get('question_type'):
                            merged['question_type'] = ai_parsed['question_type']
                except Exception:
                    pass
            if 'question_type' not in merged:
                merged['question_type'] = 'single' if merged.get('options') else 'fill'
            ai_enhanced.append(merged)
        return ai_enhanced

    async def _recognize_single(self, iflytek_text: str) -> dict:
        rule_result = parse_question(iflytek_text)

        merged = await self._ai_enhance_single(rule_result)

        return {
            'text': '',
            'parsed': {
                'stem': merged['stem'],
                'options': merged['options'],
                'answer': merged['answer'],
                'explanation': merged['explanation'],
                'question_type': merged['question_type'],
            },
        }

    async def _recognize_multi(self, iflytek_text: str) -> dict:
        text_lines = [l.strip() for l in iflytek_text.splitlines() if l.strip()]
        question_groups = _split_multiple_questions(text_lines)
        rule_questions = []
        for group_lines in question_groups:
            group_text = '\n'.join(group_lines)
            parsed = parse_question(group_text)
            if parsed['stem'] or parsed['options']:
                rule_questions.append(parsed)
        if rule_questions:
            result = {
                'questions': rule_questions,
                'count': len(rule_questions),
                'raw_segments': ['\n'.join(g) for g in question_groups]
            }
        else:
            result = {'questions': [], 'count': 0, 'raw_segments': []}

        ai_enhanced = await self._ai_enhance_multi(result)
        return {
            'text': '',
            'parsed': {'questions': ai_enhanced, 'count': len(ai_enhanced)},
        }

    async def recognize(self, filepath: str, multi: bool = False) -> dict:
        from ..config import IFLYTEK_APP_ID, IFLYTEK_API_SECRET, IFLYTEK_API_KEY

        if not IFLYTEK_APP_ID or not IFLYTEK_API_SECRET or not IFLYTEK_API_KEY:
            raise ValueError('讯飞 OCR 未配置，请在 .env 中配置 IFLYTEK_APP_ID、IFLYTEK_API_SECRET 和 IFLYTEK_API_KEY')

        try:
            iflytek_text = await iflytek_ocr_recognize_async(filepath)
        except Exception as e:
            raise ValueError(f'讯飞 OCR 调用失败: {e}')

        if not iflytek_text:
            raise ValueError('讯飞 OCR 识别结果为空，请检查图片是否清晰')

        if multi:
            return await self._recognize_multi(iflytek_text)
        else:
            return await self._recognize_single(iflytek_text)
