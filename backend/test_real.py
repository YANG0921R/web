import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

img_path = r'e:\unversity\web\backend\test_real.png'

img = Image.new('RGB', (800, 650), (245, 245, 235))
draw = ImageDraw.Draw(img)

try:
    font_q = ImageFont.truetype(r'C:\Windows\Fonts\simsun.ttc', 26)
    font_opt = ImageFont.truetype(r'C:\Windows\Fonts\simsun.ttc', 22)
except:
    font_q = ImageFont.load_default()
    font_opt = font_q

# Simulate a real test paper look
draw.text((25, 20), '1. 中国的四大发明不包括以下哪一项？', font=font_q, fill=(30, 30, 30))

# Options in a more natural layout
draw.text((25, 70), 'A. 造纸术', font=font_opt, fill=(60, 60, 60))
draw.text((25, 105), 'B. 火药', font=font_opt, fill=(60, 60, 60))
draw.text((25, 140), 'C. 指南针', font=font_opt, fill=(60, 60, 60))
draw.text((25, 175), 'D. 丝绸', font=font_opt, fill=(60, 60, 60))

draw.text((25, 225), '正确答案: D', font=font_opt, fill=(0, 100, 0))

draw.line((10, 265, 790, 265), fill=(200, 200, 200), width=1)

draw.text((25, 285), '2. "床前明月光"的下一句是？', font=font_q, fill=(30, 30, 30))
draw.text((25, 335), 'A. 低头思故乡', font=font_opt, fill=(60, 60, 60))
draw.text((25, 370), 'B. 疑是地上霜', font=font_opt, fill=(60, 60, 60))
draw.text((25, 405), 'C. 举头望明月', font=font_opt, fill=(60, 60, 60))
draw.text((25, 440), 'D. 处处闻啼鸟', font=font_opt, fill=(60, 60, 60))

draw.text((25, 490), '答案: B', font=font_opt, fill=(0, 100, 0))

img.save(img_path)
print(f'Test image saved: {img_path}')

# Test 1: Multi-question mode
import requests
print('\n=== Test: Multi-question mode ===')
with open(img_path, 'rb') as f:
    r = requests.post('http://localhost:8000/api/ocr/recognize?multi=true',
                      files={'file': ('test.png', f, 'image/png')}, timeout=60)
print(f'Status: {r.status_code}')
if r.status_code == 200:
    data = r.json()
    parsed = data['parsed']
    questions = parsed.get('questions', [])
    print(f'Detected {len(questions)} questions')
    for i, q in enumerate(questions):
        print(f'\n--- Q{i+1} ---')
        print(f'  题干: {q["stem"][:60]}...' if len(q["stem"]) > 60 else f'  题干: {q["stem"]}')
        print(f'  选项: {q["options"]}')
        print(f'  答案: {q["answer"]}')
        stem_ok = bool(q["stem"])
        options_ok = len(q["options"]) >= 3
        answer_ok = bool(q["answer"])
        print(f'  题干OK: {stem_ok}, 选项OK: {options_ok}, 答案OK: {answer_ok}')
else:
    print(f'Error: {r.text[:300]}')

# Test 2: Single question mode (crop to first question)
print('\n=== Test: Single question mode ===')
img1 = img.crop((0, 0, 800, 280))
img1_path = r'e:\unversity\web\backend\test_single.png'
img1.save(img1_path)

with open(img1_path, 'rb') as f:
    r = requests.post('http://localhost:8000/api/ocr/recognize',
                      files={'file': ('test.png', f, 'image/png')}, timeout=60)
print(f'Status: {r.status_code}')
if r.status_code == 200:
    p = r.json()['parsed']
    print(f'  题干: {p["stem"][:60]}')
    print(f'  选项: {p["options"]}')
    print(f'  答案: {p["answer"]}')
    print(f'  解析: {p["explanation"]}')
    print(f'  题型: {p.get("question_type", "-")}')
    all_ok = bool(p['stem']) and len(p['options']) >= 3 and bool(p['answer'])
    print(f'  ALL OK: {all_ok}')
else:
    print(f'Error: {r.text[:300]}')

import os
os.remove(img1_path)
os.remove(img_path)
print('\nTest images cleaned up')