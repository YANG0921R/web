import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Query
from fastapi.responses import Response
from typing import Optional, List
import os
from urllib.parse import quote
from datetime import date

from ..config import UPLOAD_DIR

from .deps import get_question_service, get_study_plan_service
from ..services.question_service import QuestionService
from ..services.study_plan_service import StudyPlanService
from ..services.ai_service import AIService
from ..services.ocr_service import OcrService
from ..services.import_service import ImportService
from ..schemas import (
    QuestionCreate, QuestionUpdate, QuestionResponse, CategoryCreate, CategoryResponse,
    PracticeGenerate, PracticeSubmit, PracticeResult, StatsOverview, StatsDistribution
)
from ..schemas.study_plan import StudyPlanCreate, StudyPlanUpdate, StudyPlanResponse
from ..exceptions import NotFoundError, ValidationError
from ..utils.ocr import parse_question

router = APIRouter()


def to_question_response(q) -> dict:
    return {
        'id': q.id, 'type': q.type, 'category': q.category, 'stem': q.stem,
        'options': q.options, 'answer': q.answer, 'explanation': q.explanation,
        'mastery': q.mastery, 'is_wrong': q.is_wrong, 'practiced': q.practiced,
        'created_at': q.created_at.isoformat() if q.created_at else None,
    }


@router.get('/questions')
def list_questions(
    category: Optional[str] = Query(None),
    type: Optional[str] = Query(None, alias='question_type'),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=500),
    service: QuestionService = Depends(get_question_service),
):
    result = service.get_questions(category=category, question_type=type, search=search, page=page, page_size=page_size)
    return {
        'items': [to_question_response(q) for q in result['items']],
        'total': result['total'],
        'page': result['page'],
        'page_size': result['page_size'],
    }


@router.get('/questions/{question_id}')
def get_question(question_id: int, service: QuestionService = Depends(get_question_service)):
    try:
        q = service.get_question(question_id)
        return to_question_response(q)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.post('/questions', status_code=201)
def create_question(data: QuestionCreate, service: QuestionService = Depends(get_question_service)):
    q = service.create_question(data.model_dump())
    return to_question_response(q)


@router.put('/questions/{question_id}')
def update_question(question_id: int, data: QuestionUpdate, service: QuestionService = Depends(get_question_service)):
    try:
        q = service.update_question(question_id, data.model_dump(exclude_none=True))
        return to_question_response(q)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.delete('/questions/{question_id}', status_code=204)
def delete_question(question_id: int, service: QuestionService = Depends(get_question_service)):
    try:
        service.delete_question(question_id)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.patch('/questions/{question_id}/wrong')
def toggle_wrong(question_id: int, service: QuestionService = Depends(get_question_service)):
    try:
        q = service.toggle_wrong_status(question_id)
        return to_question_response(q)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.patch('/questions/{question_id}/mastery')
def update_mastery(question_id: int, mastery: int = Query(..., ge=0, le=3),
                   service: QuestionService = Depends(get_question_service)):
    try:
        q = service.update_question(question_id, {'mastery': mastery})
        return to_question_response(q)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.get('/categories')
def list_categories(service: QuestionService = Depends(get_question_service)):
    categories = service.get_categories()
    return {'items': [{'name': c} for c in categories]}


@router.post('/categories', status_code=201)
def create_category(data: CategoryCreate, service: QuestionService = Depends(get_question_service)):
    try:
        return service.create_category(data.name)
    except Exception as e:
        raise ValidationError(f'分类已存在: {data.name}')


@router.delete('/categories/{category_name}', status_code=204)
def delete_category(category_name: str, service: QuestionService = Depends(get_question_service)):
    try:
        service.delete_category(category_name)
    except ValueError as e:
        raise NotFoundError(str(e))


@router.post('/practice/generate')
def generate_practice(data: PracticeGenerate, service: QuestionService = Depends(get_question_service)):
    count_val = 999999 if data.count == 'all' else int(data.count)
    questions = service.generate_practice_set(
        category=data.category, question_type=data.type,
        count=count_val, scope=data.scope,
    )
    return {'items': questions, 'total': len(questions)}


@router.post('/practice/submit')
def submit_practice(data: PracticeSubmit, service: QuestionService = Depends(get_question_service)):
    try:
        return service.submit_practice_answers(data.question_ids, data.user_answers)
    except ValueError as e:
        raise ValidationError(str(e))


@router.get('/stats/overview')
def stats_overview(service: QuestionService = Depends(get_question_service)):
    return service.get_stats_overview()


@router.get('/stats/distribution')
def stats_distribution(service: QuestionService = Depends(get_question_service)):
    return service.get_stats_distribution()


@router.post('/ocr/recognize')
async def ocr_recognize(
    file: UploadFile = File(...),
    multi: bool = Query(False, description="是否识别多题"),
    ocr_service: OcrService = Depends(lambda: OcrService())
):
    try:
        filepath = await ocr_service.save_upload_file(file)
        result = await ocr_service.recognize(filepath, multi)
        filename = os.path.basename(filepath)
        result['image_url'] = f'/uploads/{filename}'
        return result
    except ValueError as e:
        raise ValidationError(str(e))
    except Exception as e:
        raise ValidationError(f'OCR 识别失败: {str(e)}')


@router.post('/ocr/parse')
def ocr_parse(text: str = Query(...)):
    parsed = parse_question(text)
    return {'parsed': parsed}


@router.get('/export/pdf')
def export_pdf(
    category: Optional[str] = Query(None),
    question_type: Optional[str] = Query(None, alias='type'),
    search: Optional[str] = Query(None),
    question_ids: Optional[str] = Query(None),
    service: QuestionService = Depends(get_question_service),
):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from io import BytesIO

    # Register Chinese fonts
    _font_paths = [
        ('/usr/share/fonts/truetype/wqy/wqy-microhei.ttc', 0),
        r'C:\Windows\Fonts\simhei.ttf',
        r'C:\Windows\Fonts\msyh.ttc',
    ]
    _cn_font = 'Helvetica'
    for entry in _font_paths:
        if isinstance(entry, tuple):
            fp, subfont = entry
        else:
            fp, subfont = entry, None
        if os.path.isfile(fp):
            try:
                if subfont is not None:
                    pdfmetrics.registerFont(TTFont('CJKFont', fp, subfontIndex=subfont))
                else:
                    pdfmetrics.registerFont(TTFont('CJKFont', fp))
                _cn_font = 'CJKFont'
                break
            except Exception:
                continue

    ids_list: Optional[List[int]] = None
    if question_ids:
        try:
            ids_list = [int(x) for x in question_ids.split(',') if x.strip()]
        except ValueError:
            pass

    result = service.get_questions(
        page=1, page_size=5000,
        category=None if ids_list else category,
        question_type=question_type, search=search,
        question_ids=ids_list,
    )
    questions = result['items']

    if not questions:
        raise ValidationError('题库为空，无法导出')

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm, leftMargin=15*mm, rightMargin=15*mm)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('Title', parent=styles['Title'], fontName=_cn_font, fontSize=20, spaceAfter=8, alignment=TA_CENTER, textColor='#1677ff')
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'], fontName=_cn_font, fontSize=10, spaceAfter=16, alignment=TA_CENTER, textColor='#999')
    q_style = ParagraphStyle('Question', parent=styles['Normal'], fontName=_cn_font, fontSize=11, spaceAfter=4, leading=20, alignment=TA_LEFT)
    opt_style = ParagraphStyle('Option', parent=styles['Normal'], fontName=_cn_font, fontSize=10.5, spaceAfter=2, leading=18, leftIndent=20, alignment=TA_LEFT)
    ans_style = ParagraphStyle('Answer', parent=styles['Normal'], fontName=_cn_font, fontSize=10.5, spaceAfter=2, leading=18, textColor='#52c41a', leftIndent=8, alignment=TA_LEFT)
    expl_style = ParagraphStyle('Explanation', parent=styles['Normal'], fontName=_cn_font, fontSize=10, spaceAfter=4, leading=16, textColor='#d48806', leftIndent=8, alignment=TA_LEFT)
    sep_style = ParagraphStyle('Sep', parent=styles['Normal'], fontName=_cn_font, fontSize=6, spaceAfter=6, textColor='#e8e8e8', alignment=TA_CENTER)

    type_labels = {'single': '单选', 'multiple': '多选', 'judge': '判断', 'fill': '填空', 'essay': '简答'}

    # Build filter description
    filter_parts = []
    if category:
        filter_parts.append(f'分类: {category}')
    if question_type:
        filter_parts.append(f'题型: {type_labels.get(question_type, question_type)}')
    if search:
        filter_parts.append(f'搜索: {search}')
    filter_desc = '  |  '.join(filter_parts) if filter_parts else '全部题目'

    elements = []
    elements.append(Paragraph('题目集', title_style))
    elements.append(Paragraph(f'{filter_desc}  |  共 {len(questions)} 题', subtitle_style))
    elements.append(Spacer(1, 6))

    for i, q_data in enumerate(questions):
        q = service.get_question(q_data.id)
        header = f'{i + 1}. [{type_labels.get(q.type, q.type)}] [{q.category or "未分类"}]'
        elements.append(Paragraph(f'<b>{header}</b>', q_style))
        stem_html = q.stem.replace('\n', '<br/>')
        elements.append(Paragraph(stem_html, q_style))
        if q.options:
            for j, opt in enumerate(q.options):
                label = chr(65 + j)
                opt_text = opt
                if opt.startswith(f'{label}. ') or opt.startswith(f'{label}.') or opt.startswith(f'{label}.'):
                    opt_text = opt
                else:
                    opt_text = f'{label}. {opt}'
                elements.append(Paragraph(opt_text, opt_style))
        if q.answer:
            elements.append(Paragraph(f'<b>答案: {q.answer}</b>', ans_style))
        if q.explanation:
            expl_html = q.explanation.replace('\n', '<br/>')
            elements.append(Paragraph(f'解析: {expl_html}', expl_style))
        elements.append(Paragraph('─' * 60, sep_style))

    doc.build(elements)
    buf.seek(0)
    return Response(content=buf.getvalue(), media_type='application/pdf',
                    headers={'Content-Disposition': f"attachment; filename*=UTF-8''{quote('题目集.pdf')}"})


from ..services.ai_service import AIService

@router.post('/ai/evaluate')
async def ai_evaluate(
    stem: str,
    options: Optional[List[str]] = Query(None),
    answer: Optional[str] = Query(None),
    explanation: Optional[str] = Query(None),
    ai_service: AIService = Depends(lambda: AIService())
):
    if not ai_service.is_configured():
        raise ValidationError('AI服务未配置，请设置 OPENAI_API_KEY')

    question = {
        'stem': stem,
        'options': options or [],
        'answer': answer or '',
        'explanation': explanation or '',
    }

    result = await ai_service.evaluate_question(question)
    if not result:
        raise ValidationError('AI评价失败')

    return {'evaluation': result}


@router.post('/ai/generate-explanation')
async def ai_generate_explanation(
    stem: str,
    options: Optional[List[str]] = Query(None),
    answer: Optional[str] = Query(None),
    ai_service: AIService = Depends(lambda: AIService())
):
    if not ai_service.is_configured():
        raise ValidationError('AI服务未配置，请设置 OPENAI_API_KEY')

    question = {
        'stem': stem,
        'options': options or [],
        'answer': answer or '',
    }

    result = await ai_service.generate_explanation(question)
    if not result:
        raise ValidationError('生成解析失败')

    return {'explanation': result}


@router.post('/ai/analyze-stats')
async def ai_analyze_stats(
    ai_service: AIService = Depends(lambda: AIService()),
    service: QuestionService = Depends(get_question_service)
):
    if not ai_service.is_configured():
        raise ValidationError('AI服务未配置，请设置 OPENAI_API_KEY')

    overview = service.get_stats_overview()
    distribution = service.get_stats_distribution()

    stats_data = {
        **overview,
        'category_distribution': distribution.get('category_distribution', []),
        'mastery_distribution': distribution.get('mastery_distribution', []),
    }

    result = await ai_service.analyze_stats(stats_data)
    if not result:
        raise ValidationError('分析失败')

    return {'analysis': result}


@router.post('/ai/summarize-learning')
async def ai_summarize_learning(
    question_ids: Optional[List[int]] = Query(None),
    ai_service: AIService = Depends(lambda: AIService()),
    service: QuestionService = Depends(get_question_service)
):
    if not ai_service.is_configured():
        raise ValidationError('AI服务未配置，请设置 OPENAI_API_KEY')

    questions = []
    if question_ids:
        for q_id in question_ids[:20]:
            try:
                q = service.get_question(q_id)
                questions.append({'stem': q.stem, 'answer': q.answer})
            except Exception:
                pass
    else:
        result = service.get_questions(page=1, page_size=20)
        for q_data in result['items']:
            q = service.get_question(q_data['id'])
            questions.append({'stem': q.stem, 'answer': q.answer})

    result = await ai_service.summarize_learning(questions)
    if not result:
        raise ValidationError('总结失败')

    return {'summary': result}


@router.get('/ai/status')
def ai_status(ai_service: AIService = Depends(lambda: AIService())):
    return {'configured': ai_service.is_configured()}


@router.get('/plans/{plan_date}')
def get_plans_by_date(
    plan_date: date,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    return service.get_plans_by_date(plan_date)


@router.get('/plans/week/{reference_date}')
def get_plans_for_week(
    reference_date: date,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    return service.get_plans_for_week(reference_date)


@router.post('/plans', status_code=201)
def create_plan(
    data: StudyPlanCreate,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    return service.create_plan(data.model_dump())


@router.put('/plans/{plan_id}')
def update_plan(
    plan_id: int,
    data: StudyPlanUpdate,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    result = service.update_plan(plan_id, data.model_dump(exclude_none=True))
    if not result:
        raise NotFoundError(f'学习计划不存在: {plan_id}')
    return result


@router.patch('/plans/{plan_id}/toggle')
def toggle_plan(
    plan_id: int,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    result = service.toggle_plan(plan_id)
    if not result:
        raise NotFoundError(f'学习计划不存在: {plan_id}')
    return result


@router.delete('/plans/{plan_id}', status_code=204)
def delete_plan(
    plan_id: int,
    service: StudyPlanService = Depends(get_study_plan_service),
):
    if not service.delete_plan(plan_id):
        raise NotFoundError(f'学习计划不存在: {plan_id}')


async def _save_upload_file(file: UploadFile) -> str:
    content = await file.read()
    ext = os.path.splitext(file.filename or 'file')[1] or '.bin'
    filename = f'{uuid.uuid4()}{ext}'
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, 'wb') as f:
        f.write(content)
    return filepath


@router.post('/import/docx')
async def import_docx(file: UploadFile = File(...)):
    import_service = ImportService()
    filepath = await _save_upload_file(file)
    questions = await import_service.import_from_docx(filepath)
    return {'items': questions, 'count': len(questions)}


@router.post('/import/xlsx')
async def import_xlsx(file: UploadFile = File(...)):
    import_service = ImportService()
    filepath = await _save_upload_file(file)
    questions = await import_service.import_from_xlsx(filepath)
    return {'items': questions, 'count': len(questions)}


@router.post('/import/pdf')
async def import_pdf(file: UploadFile = File(...)):
    import_service = ImportService()
    filepath = await _save_upload_file(file)
    questions = await import_service.import_from_pdf(filepath)
    return {'items': questions, 'count': len(questions)}
