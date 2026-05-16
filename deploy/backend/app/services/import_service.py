import logging
import re
from typing import List, Optional, Dict
from ..utils.ocr import parse_question

logger = logging.getLogger(__name__)


class ImportService:
    def _parse_text_to_questions(self, text: str) -> List[dict]:
        from ..utils.ocr import _split_multiple_questions
        text_lines = [l.strip() for l in text.splitlines() if l.strip()]
        segments = _split_multiple_questions(text_lines)
        questions = []
        for seg in segments:
            try:
                segment_text = '\n'.join(seg)
                parsed = parse_question(segment_text)
                if parsed.get('stem') or parsed.get('options'):
                    questions.append({
                        'type': 'single' if parsed.get('options') else 'fill',
                        'category': '未分类',
                        'stem': parsed.get('stem', ''),
                        'options': parsed.get('options', []),
                        'answer': parsed.get('answer', ''),
                        'explanation': parsed.get('explanation', ''),
                    })
            except Exception:
                logger.exception('解析题目片段失败')
        return questions

    async def import_from_docx(self, filepath: str) -> List[dict]:
        try:
            from docx import Document
            doc = Document(filepath)
            text = '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
            return self._parse_text_to_questions(text)
        except Exception:
            logger.exception('解析 docx 文件失败')
            return []

    async def import_from_xlsx(self, filepath: str) -> List[dict]:
        try:
            from openpyxl import load_workbook
            wb = load_workbook(filepath, read_only=True)
            ws = wb.active
            questions = []
            headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
            field_mapping = self._map_excel_headers(headers)
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not any(row):
                    continue
                q = {}
                for i, val in enumerate(row):
                    if i < len(headers) and headers[i]:
                        header_lower = headers[i].strip().lower()
                        field = field_mapping.get(header_lower, header_lower)
                        q[field] = str(val or '')
                if q.get('stem'):
                    options_str = q.get('options', '')
                    if options_str and not isinstance(options_str, list):
                        q['options'] = self._parse_options_string(options_str)
                    questions.append(q)
            return questions
        except Exception:
            logger.exception('解析 xlsx 文件失败')
            return []

    async def import_from_pdf(self, filepath: str) -> List[dict]:
        try:
            import pdfplumber
            text = ''
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'
            if not text.strip():
                return []
            return self._parse_text_to_questions(text)
        except Exception:
            logger.exception('解析 pdf 文件失败')
            return []

    def _parse_options_string(self, options_str: str) -> List[str]:
        results = []
        for sep in ['.', ',', '、', '．', ')', '）']:
            pattern = rf'([A-Da-d])\s*{re.escape(sep)}\s*'
            parts = re.split(pattern, options_str)
            if len(parts) >= 3:
                break
        else:
            if options_str.strip():
                return [options_str.strip()]
            return results
        current = ''
        for i, part in enumerate(parts):
            if re.match(r'^[A-Da-d]$', part.strip()):
                if current:
                    results.append(current.strip())
                current = part + '. '
            else:
                current += part
        if current:
            results.append(current.strip())
        for i, opt in enumerate(results):
            expected = chr(65 + i)
            if not opt.startswith(expected):
                results[i] = f'{expected}. {opt}'
        return results

    def _map_excel_headers(self, headers: List[str]) -> Dict[str, str]:
        mapping = {}
        header_lower = {h.strip().lower(): h for h in headers if h}
        for keyword, field in [
            ('题干', 'stem'), ('题目', 'stem'), ('question', 'stem'), ('stem', 'stem'),
            ('选项', 'options'), ('options', 'options'), ('option', 'options'),
            ('答案', 'answer'), ('answer', 'answer'), ('key', 'answer'),
            ('解析', 'explanation'), ('explanation', 'explanation'), ('note', 'explanation'),
            ('题型', 'type'), ('type', 'type'), ('category', 'category'), ('分类', 'category'),
        ]:
            for key in header_lower:
                if keyword in key:
                    mapping[key] = field
                    break
        return mapping