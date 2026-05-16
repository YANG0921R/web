import re
import logging
from typing import List, Tuple

from PIL import Image

from .image_processor import (
    _clean_chinese_spaces,
)

logger = logging.getLogger(__name__)


def _is_option_line(line_text: str) -> Tuple[bool, str]:
    stripped = line_text.strip().upper()
    for sep in ['.', ',', '、', '．', ')', '）']:
        pat = rf'^([A-D])\s*{re.escape(sep)}\s*'
        if re.match(pat, stripped):
            return True, re.match(pat, stripped).group(1)
    m2 = re.match(r'^([A-D])\s{2,}(?!\d)', stripped)
    if m2:
        return True, m2.group(1)
    m3 = re.match(r'^([A-D])\s(?=[\u4e00-\u9fffA-D])', stripped)
    if m3:
        return True, m3.group(1)
    m4 = re.match(r'^[（(]\s*([A-D])\s*[)）]\s*', stripped)
    if m4:
        return True, m4.group(1)
    return False, ''


def _detect_handwritten_marks_in_image(
    image_path: str,
    option_lines: List[dict],
    img_width: int,
    img_height: int,
) -> List[int]:
    img = Image.open(image_path)
    gray = img.convert('L')

    SCALE_X = 1
    SCALE_Y = 1
    if img_width > 0 and img_height > 0:
        base_w, base_h = img.size
        SCALE_X = base_w / max(img_width, 1)
        SCALE_Y = base_h / max(img_height, 1)

    marked_indices = []

    for idx, line in enumerate(option_lines):
        cx = int(line['x'] * SCALE_X)
        cy = int(line['y'] * SCALE_Y)
        cw = int(line['w'] * SCALE_X)
        ch = int(line['h'] * SCALE_Y)

        score = 0

        check_left = max(0, cx - int(50 * SCALE_X))
        check_right = cx + int(10 * SCALE_X)
        check_top = max(0, cy - int(10 * SCALE_Y))
        check_bottom = min(gray.height, cy + ch + int(10 * SCALE_Y))

        mark_region = gray.crop((check_left, check_top, check_right, check_bottom))
        pixels = list(mark_region.getdata())
        dark_count = sum(1 for p in pixels if p < 100)
        total = len(pixels)
        dark_ratio = dark_count / max(total, 1)

        if dark_ratio > 0.08:
            score += dark_ratio * 10

        under_top = min(gray.height, cy + ch)
        under_bottom = min(gray.height, cy + ch + int(12 * SCALE_Y))
        if under_bottom > under_top:
            under_region = gray.crop((cx, under_top, cx + cw, under_bottom))
            under_pixels = list(under_region.getdata())
            under_dark = sum(1 for p in under_pixels if p < 100)
            under_ratio = under_dark / max(len(under_pixels), 1)
            if under_ratio > 0.15:
                score += under_ratio * 8

        on_region_left = max(0, cx - int(5 * SCALE_X))
        on_region = gray.crop((on_region_left, check_top, cx + min(cw, int(20 * SCALE_X)), check_bottom))
        on_pixels = list(on_region.getdata())
        on_dark = sum(1 for p in on_pixels if p < 80)
        on_ratio = on_dark / max(len(on_pixels), 1)
        if on_ratio > 0.12:
            score += on_ratio * 6

        if score > 0.3:
            marked_indices.append((idx, score))

    marked_indices.sort(key=lambda x: -x[1])
    return [mi[0] for mi in marked_indices]


def _extract_answer_from_line(line: str) -> str:
    stripped = line.strip()
    cleaned = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', stripped)
    cleaned = re.sub(r'(?<=[\u4e00-\u9fff])\s*(?=[：:])\s*', '', cleaned)
    patterns = [
        r'答案\s*[：:\s]*\s*([A-Da-d6805])',
        r'正确答案\s*[：:\s]*\s*([A-Da-d6805])',
        r'正确选项\s*[：:\s]*\s*([A-Da-d6805])',
        r'标准答案\s*[：:\s]*\s*([A-Da-d6805])',
        r'[【\[]\s*答案\s*[】\]]\s*[：:\s]*\s*([A-Da-d6805])',
    ]
    for pat in patterns:
        m = re.search(pat, cleaned)
        if m:
            ans = m.group(1).upper()
            ans = ans.replace('8', 'B').replace('6', 'B').replace('0', 'D').replace('5', 'B')
            return ans
    return ''


def _get_label_letter(line_text: str) -> str:
    m = re.match(r'^([A-Da-d])', line_text.strip())
    return m.group(1).upper() if m else ''


def _split_multiple_questions(text_lines: List[str]) -> List[List[str]]:
    if not text_lines:
        return []

    full_text = '\n'.join(text_lines)

    middle_markers = re.finditer(
        r'(?<!\d)(\d{1,2})\s*[.、）)\s]\s*(?=[\u4e00-\u9fffA-D"\'“‘（(])',
        full_text
    )
    markers = []
    for m in middle_markers:
        num_str = m.group(1).lstrip('0')
        if num_str.isdigit():
            markers.append((m.start(), m.end(), num_str))

    if len(markers) >= 2:
        questions = []
        for i, (start, end, num) in enumerate(markers):
            seg_start = start
            seg_end = markers[i + 1][0] if i + 1 < len(markers) else len(full_text)
            segment = full_text[seg_start:seg_end].strip()
            if segment:
                questions.append(segment.split('\n'))
        if questions:
            return questions

    question_number_patterns = [
        r'^[（(]?\d+[).、\s]',
        r'^\d+[.、）)\s]+',
        r'^\d+\.',
    ]

    def is_question_number_line(text: str) -> bool:
        for pattern in question_number_patterns:
            if re.match(pattern, text):
                return True
        return False

    question_number_indices = []
    for i, line in enumerate(text_lines):
        stripped = line.strip()
        if stripped and is_question_number_line(stripped):
            question_number_indices.append(i)

    if len(question_number_indices) >= 1:
        questions = []
        for i, start_idx in enumerate(question_number_indices):
            end_idx = question_number_indices[i + 1] if i + 1 < len(question_number_indices) else len(text_lines)
            question_lines = []
            for line in text_lines[start_idx:end_idx]:
                stripped = line.strip()
                if stripped:
                    question_lines.append(stripped)
            if question_lines:
                questions.append(question_lines)
        if questions:
            return questions

    q_with_options = []
    temp_q = []
    for line in text_lines:
        stripped = line.strip()
        is_opt, _ = _is_option_line(stripped)
        if is_opt:
            if temp_q and temp_q[-1] and not _is_option_line(temp_q[-1])[0]:
                q_with_options.append(temp_q)
                temp_q = []
        temp_q.append(stripped)
    if temp_q:
        q_with_options.append(temp_q)

    if len(q_with_options) > 1:
        return q_with_options

    return [text_lines]


def _rebuild_option_lines(text: str) -> str:
    result_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            result_lines.append('')
            continue
        result_lines.append(stripped)
    return '\n'.join(result_lines)


def _find_option_indices(lines: List[str]) -> List[int]:
    indices = []
    for i, line in enumerate(lines):
        stripped = line.strip().upper()
        for letter in 'ABCD':
            for sep in ['.', ',', '、', '．', ')', '）', ' ']:
                if stripped.startswith(f"{letter}{sep}") and len(stripped) > 1:
                    indices.append(i)
                    break
            if i in indices:
                break
    return indices


def _try_split_options_in_line(line: str) -> List[str]:
    line = line.strip()
    if not line:
        return [line]
    parts = re.split(r'(?<=[^\s])(?=[A-Da-d]\s*[.,、．)）\s])', line)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) < 2:
        return [line]
    result = []
    for p in parts:
        is_opt, _ = _is_option_line(p)
        if is_opt:
            result.append(p)
        else:
            if result:
                result[-1] = result[-1] + ' ' + p
            else:
                result.append(p)
    return result if len(result) >= 2 else [line]


def parse_question(text: str) -> dict:
    result = {"stem": "", "options": [], "answer": "", "explanation": ""}
    if not text:
        return result

    text = _rebuild_option_lines(text)
    raw_lines = text.splitlines()
    raw_lines = [l for l in raw_lines if l.strip()]

    option_indices = _find_option_indices(raw_lines)

    if not option_indices:
        expanded_lines = []
        for line in raw_lines:
            parts = _try_split_options_in_line(line)
            expanded_lines.extend(parts)
        raw_lines = [l for l in expanded_lines if l.strip()]
        option_indices = _find_option_indices(raw_lines)

    if not option_indices:
        result["stem"] = _clean_chinese_spaces(' '.join(raw_lines))
        return result

    answer = ''
    option_labels = []
    option_texts = []
    stem_lines = []
    explanation_lines = []
    seen_options = False
    answer_found = False

    for i, line in enumerate(raw_lines):
        stripped = line.strip()
        if not stripped:
            continue

        extracted_answer = _extract_answer_from_line(stripped)
        if extracted_answer:
            answer = extracted_answer
            answer_found = True
            continue

        if i in option_indices:
            opt_match = re.match(r'^([A-Da-d])\s*[.,、．)）\s]\s*(.*)', stripped)
            if opt_match:
                option_labels.append(opt_match.group(1).upper())
                option_texts.append(opt_match.group(2).strip())
                seen_options = True
                continue

        if answer_found:
            explanation_lines.append(stripped)
        elif seen_options:
            explanation_lines.append(stripped)
        else:
            stem_lines.append(stripped)

    if not answer:
        for line in raw_lines:
            a = _extract_answer_from_line(line)
            if a:
                answer = a
                break

    if not option_labels:
        for line in raw_lines:
            stripped = line.strip()
            opt_match = re.match(r'^([A-Da-d])\s*[.,、．)）\s]\s*(.*)', stripped)
            if opt_match:
                option_labels.append(opt_match.group(1).upper())
                option_texts.append(opt_match.group(2).strip())

    if not option_labels:
        idx = 0
        for line in raw_lines:
            stripped = line.strip().upper()
            expected = chr(65 + idx)
            if stripped.startswith(expected) and len(stripped) > 1:
                rest = re.sub(r'^[A-D][.,、．)）\s]\s*', '', line, count=1)
                option_labels.append(expected)
                option_texts.append(rest.strip())
                idx += 1

    for i in range(len(option_texts)):
        opt_text = option_texts[i]
        ans_in_opt = _extract_answer_from_line(opt_text)
        if ans_in_opt and not answer:
            answer = ans_in_opt
            clean = re.sub(r'答案\s*[：:\s]*\s*[A-Da-d85]', '', opt_text, flags=re.IGNORECASE).strip()
            clean = re.sub(r'[【\[]\s*答案\s*[】\]][：:\s]*[A-Da-d85]', '', clean, flags=re.IGNORECASE).strip()
            option_texts[i] = clean

    if stem_lines and option_labels and len(option_labels) < 4:
        expected_labels = [chr(65 + j) for j in range(4)]
        for maybe_a in ['么', 'A', '八', '^']:
            if len(option_labels) >= 4:
                break
            last_line = stem_lines[-1] if stem_lines else ''
            if maybe_a in last_line:
                parts = last_line.rsplit(maybe_a, 1)
                if len(parts) == 2:
                    after = parts[1].strip()
                    if after:
                        missing = [l for l in expected_labels if l not in set(option_labels)]
                        if missing:
                            before_part = parts[0].strip()
                            stem_lines[-1] = before_part if before_part else ''
                            option_labels.insert(0, missing[0])
                            option_texts.insert(0, after)

    if option_labels and option_texts:
        min_len = min(len(option_labels), len(option_texts))
        cleaned = []
        for i in range(min_len):
            ct = _clean_chinese_spaces(option_texts[i])
            cleaned.append(f"{option_labels[i]}. {ct}")
        result["options"] = cleaned

    if answer:
        idx = ord(answer) - 65
        if 0 <= idx < len(option_texts):
            txt = _clean_chinese_spaces(option_texts[idx])
            result["answer"] = f"{answer}. {txt}"
        else:
            result["answer"] = answer

    if stem_lines:
        lines_to_join = [l for l in stem_lines if l and l.strip()]
        raw_stem = "\n".join(lines_to_join)
        raw_stem = re.sub(r'^\d+[\.\-\s、）\)]\s*', '', raw_stem)
        raw_stem = re.sub(r'^[（(]\d+[)）]\s*', '', raw_stem)
        for ch in ['么', '八', '^']:
            raw_stem = raw_stem.replace(ch, '').strip()
        raw_stem = re.sub(r'正确答案\s*[：:\s]*\s*[A-Da-d]', '', raw_stem)
        raw_stem = re.sub(r'答案\s*[：:\s]*\s*[A-Da-d]', '', raw_stem)
        raw_stem = _clean_chinese_spaces(raw_stem)
        result["stem"] = raw_stem.strip()

    if explanation_lines:
        expl = "\n".join(explanation_lines).strip()
        if expl:
            result["explanation"] = _clean_chinese_spaces(expl)

    return result
