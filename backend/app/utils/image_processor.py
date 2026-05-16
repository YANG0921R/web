import re
import math
import logging
from typing import List, Tuple, Optional

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

logger = logging.getLogger(__name__)


def _deskew_image(img: Image.Image) -> Image.Image:
    gray = img.convert('L')
    arr = np.array(gray)
    arr = 255 - arr
    coords = np.column_stack(np.where(arr > 30))
    if len(coords) < 100:
        return img
    try:
        angle = 0.0
        best_score = -1
        for a in range(-15, 16):
            center = (float(img.width) / 2, float(img.height) / 2)
            rot = gray.rotate(a, center=center, expand=False, fillcolor=255)
            h_proj = np.sum(255 - np.array(rot), axis=1)
            variance = np.var(h_proj)
            if variance > best_score:
                best_score = variance
                angle = a
        if abs(angle) >= 1:
            img = img.rotate(angle, center=center, expand=False, fillcolor=(255, 255, 255))
    except Exception:
        pass
    return img


def _auto_crop(img: Image.Image, border_threshold: int = 240) -> Image.Image:
    gray = img.convert('L')
    arr = np.array(gray)
    mask = arr < border_threshold
    rows = np.any(mask, axis=1)
    cols = np.any(mask, axis=0)
    ymin, ymax = np.where(rows)[0][[0, -1]] if rows.any() else (0, arr.shape[0] - 1)
    xmin, xmax = np.where(cols)[0][[0, -1]] if cols.any() else (0, arr.shape[1] - 1)
    padding = 10
    ymin = max(0, ymin - padding)
    xmin = max(0, xmin - padding)
    ymax = min(arr.shape[0] - 1, ymax + padding)
    xmax = min(arr.shape[1] - 1, xmax + padding)
    return img.crop((xmin, ymin, xmax, ymax))


def _sauvola_threshold(arr: np.ndarray, window_size: int = 25, k: float = 0.2, r: float = 128) -> np.ndarray:
    arr_float = arr.astype(np.float32)
    h, w = arr.shape
    if h * w > 4000 * 4000:
        return (arr_float > _otsu_threshold(arr)).astype(np.uint8) * 255
    from numpy.lib.stride_tricks import sliding_window_view
    pad = window_size // 2
    try:
        padded = np.pad(arr_float, pad, mode='reflect')
        windows = sliding_window_view(padded, (window_size, window_size))
        windows = windows.reshape(h, w, -1)
        mean = windows.mean(axis=2)
        std = windows.std(axis=2)
        threshold = mean * (1 + k * ((std / r) - 1))
        binary = (arr_float > threshold).astype(np.uint8) * 255
    except Exception:
        binary = (arr_float > _otsu_threshold(arr)).astype(np.uint8) * 255
    return binary


def _otsu_threshold(arr: np.ndarray) -> int:
    hist, bins = np.histogram(arr, bins=256, range=(0, 256))
    hist = hist.astype(float)
    total = hist.sum()
    sum_total = np.dot(np.arange(256), hist)
    sum_b = 0.0
    w_b = 0.0
    max_var = 0.0
    threshold = 0
    for t in range(256):
        w_b += hist[t]
        if w_b == 0:
            continue
        w_f = total - w_b
        if w_f == 0:
            break
        sum_b += t * hist[t]
        m_b = sum_b / w_b
        m_f = (sum_total - sum_b) / w_f
        var = w_b * w_f * (m_b - m_f) ** 2
        if var > max_var:
            max_var = var
            threshold = t
    return threshold


def _preprocess_image_advanced(image_path: str) -> Image.Image:
    img = Image.open(image_path)
    img = _auto_crop(img)
    w, h = img.size
    if w < 200 or h < 200:
        scale = max(600 / w, 600 / h, 2.0)
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)
    img = _deskew_image(img)
    gray = img.convert('L')
    enhanced = ImageEnhance.Contrast(gray).enhance(1.6)
    sharpened = ImageEnhance.Sharpness(enhanced).enhance(1.3)
    denoised = sharpened.filter(ImageFilter.MedianFilter(3))
    arr = np.array(denoised)
    binary = (arr > _otsu_threshold(arr)).astype(np.uint8) * 255
    return Image.fromarray(binary, mode='L')


def _preprocess_image_clahe(image_path: str) -> Image.Image:
    img = Image.open(image_path)
    img = _auto_crop(img)
    w, h = img.size
    if w < 200 or h < 200:
        scale = max(600 / w, 600 / h, 2.0)
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)
    img = _deskew_image(img)
    gray = img.convert('L')
    arr = np.array(gray, dtype=np.uint8)
    tile_size = max(8, min(arr.shape) // 8)
    clahe = _clahe_equalized(arr, clip_limit=3.0, tile_size=tile_size)
    denoised = Image.fromarray(clahe, mode='L').filter(ImageFilter.MedianFilter(3))
    return denoised


def _clahe_equalized(arr: np.ndarray, clip_limit: float = 3.0, tile_size: int = 8) -> np.ndarray:
    h, w = arr.shape
    tiles_h = max(2, h // tile_size)
    tiles_w = max(2, w // tile_size)
    actual_tile_h = h // tiles_h
    actual_tile_w = w // tiles_w
    result = np.zeros_like(arr)
    for ti in range(tiles_h):
        for tj in range(tiles_w):
            y_start = ti * actual_tile_h
            y_end = min((ti + 1) * actual_tile_h, h)
            x_start = tj * actual_tile_w
            x_end = min((tj + 1) * actual_tile_w, w)
            tile = arr[y_start:y_end, x_start:x_end]
            hist, _ = np.histogram(tile, bins=256, range=(0, 256))
            clip = int(clip_limit * tile.size / 256)
            excess = np.sum(np.maximum(hist - clip, 0))
            hist = np.minimum(hist, clip)
            hist += excess // 256
            cdf = hist.cumsum()
            cdf = (cdf - cdf.min()) * 255 / max(cdf.max() - cdf.min(), 1)
            cdf = np.clip(cdf, 0, 255).astype(np.uint8)
            tile_eq = cdf[tile]
            result[y_start:y_end, x_start:x_end] = tile_eq
    return result


def _preprocess_image_light(image_path: str) -> Image.Image:
    img = Image.open(image_path)
    gray = img.convert('L')
    enhanced = ImageEnhance.Contrast(gray).enhance(1.5)
    sharpened = ImageEnhance.Sharpness(enhanced).enhance(1.3)
    return sharpened


def _postprocess_ocr_text(text: str) -> str:
    cyrillic_replacements = {
        'у': 'y', 'е': 'e', 'а': 'a', 'о': 'o', 'с': 'c',
        'Т': 'T', 'Н': 'H', 'М': 'M', 'В': 'B', 'К': 'K', 'Е': 'E',
        'А': 'A', 'О': 'O', 'С': 'C', 'Х': 'X', 'Р': 'P',
    }
    processed = []
    for line in text.split('\n'):
        for old, new in cyrillic_replacements.items():
            line = line.replace(old, new)
        processed.append(line)
    text = '\n'.join(processed)
    text = re.sub(r'(?<=[\u4e00-\u9fff])[lI|](?=[\u4e00-\u9fff])', '一', text)
    text = re.sub(r'(?<=\d)[lI|](?=\d)', '1', text)
    text = re.sub(r'(?<=\d)[Oo](?=\d)', '0', text)
    text = re.sub(r'(?<=\d)[Ss](?=\d)', '5', text)
    text = re.sub(r'(?<=[A-Za-z])0(?=[A-Za-z])', 'O', text)
    text = re.sub(r'(?<=[A-Za-z])8(?=[A-Za-z])', 'B', text)
    text = text.replace('（', '(').replace('）', ')').replace('【', '[').replace('】', ']')
    text = text.replace('①', '(1)').replace('②', '(2)').replace('③', '(3)')
    text = text.replace('④', '(4)').replace('⑤', '(5)').replace('⑥', '(6)')
    text = text.replace('⑦', '(7)').replace('⑧', '(8)').replace('⑨', '(9)').replace('⑩', '(10)')
    text = re.sub(r'(\d)\s*\.\s*(\d)\s*\.\s*(\d)', r'\1.\2.\3', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'(?<=[\u4e00-\u9fff])([A-Za-z])(?=[\u4e00-\u9fff])', r' \1 ', text)
    text = re.sub(r'(?<=[\u4e00-\u9fff])(\d+)(?=[\u4e00-\u9fff])', r'\1', text)
    return text.strip()


def _clean_chinese_spaces(text: str) -> str:
    text = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', text)
    text = re.sub(r'(?<=[，。、；：？）】])\s+(?=[\u4e00-\u9fff])', '', text)
    return text