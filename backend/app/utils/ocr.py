import logging

from app.utils.image_processor import (
    _deskew_image,
    _auto_crop,
    _sauvola_threshold,
    _otsu_threshold,
    _preprocess_image_advanced,
    _preprocess_image_clahe,
    _clahe_equalized,
    _preprocess_image_light,
    _postprocess_ocr_text,
    _clean_chinese_spaces,
)
from app.utils.question_parser import (
    _is_option_line,
    _get_label_letter,
    _detect_handwritten_marks_in_image,
    _extract_answer_from_line,
    _split_multiple_questions,
    _rebuild_option_lines,
    _find_option_indices,
    _try_split_options_in_line,
    parse_question,
)

logger = logging.getLogger(__name__)
