import axios from 'axios'
import type {
  Question, QuestionCreate, QuestionUpdate, PaginatedQuestions,
  Category, PracticeConfig, PracticeQuestion, PracticeResult,
  StatsOverview, StatsDistribution, OcrResult,
  ImportResult, StudyPlan, StudyPlanCreate, StudyPlanUpdate, StudyPlanWeek, StudyPlanStats,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.response.use(
  (res) => res,
  (error) => {
    const msg = error.response?.data?.detail || error.message || '请求失败'
    return Promise.reject(new Error(msg))
  },
)

export async function getQuestions(params?: {
  category?: string
  question_type?: string
  search?: string
  page?: number
  page_size?: number
}): Promise<PaginatedQuestions> {
  const res = await api.get('/questions', { params })
  return res.data
}

export async function getQuestion(id: number): Promise<Question> {
  const res = await api.get(`/questions/${id}`)
  return res.data
}

export async function createQuestion(data: QuestionCreate): Promise<Question> {
  const res = await api.post('/questions', data)
  return res.data
}

export async function updateQuestion(id: number, data: QuestionUpdate): Promise<Question> {
  const res = await api.put(`/questions/${id}`, data)
  return res.data
}

export async function deleteQuestion(id: number): Promise<void> {
  await api.delete(`/questions/${id}`)
}

export async function toggleWrong(id: number): Promise<Question> {
  const res = await api.patch(`/questions/${id}/wrong`)
  return res.data
}

export async function updateMastery(id: number, mastery: number): Promise<Question> {
  const res = await api.patch(`/questions/${id}/mastery`, null, { params: { mastery } })
  return res.data
}

export async function getCategories(): Promise<{ items: Category[] }> {
  const res = await api.get('/categories')
  return res.data
}

export async function createCategory(name: string): Promise<Category> {
  const res = await api.post('/categories', { name })
  return res.data
}

export async function deleteCategory(name: string): Promise<void> {
  await api.delete(`/categories/${encodeURIComponent(name)}`)
}

export async function generatePractice(params: PracticeConfig): Promise<{ items: PracticeQuestion[]; total: number }> {
  const res = await api.post('/practice/generate', params)
  return res.data
}

export async function submitPractice(questionIds: number[], userAnswers: string[]): Promise<PracticeResult> {
  const res = await api.post('/practice/submit', { question_ids: questionIds, user_answers: userAnswers })
  return res.data
}

export async function getStatsOverview(): Promise<StatsOverview> {
  const res = await api.get('/stats/overview')
  return res.data
}

export async function getStatsDistribution(): Promise<StatsDistribution> {
  const res = await api.get('/stats/distribution')
  return res.data
}

export async function ocrRecognize(file: File, multi: boolean = false): Promise<OcrResult> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post('/ocr/recognize', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    params: { multi },
  })
  return res.data
}

export interface AIEvaluation {
  difficulty: string
  knowledge_points: string[]
  quality_score: number
  suggestions: string
  target_audience: string
}

export async function aiEvaluate(
  stem: string,
  options?: string[],
  answer?: string,
  explanation?: string
): Promise<{ evaluation: AIEvaluation }> {
  const params: Record<string, any> = { stem }
  if (options && options.length > 0) params.options = options
  if (answer) params.answer = answer
  if (explanation) params.explanation = explanation
  const res = await api.post('/ai/evaluate', null, { params })
  return res.data
}

export async function aiGenerateExplanation(
  stem: string,
  options?: string[],
  answer?: string
): Promise<{ explanation: string }> {
  const params: Record<string, any> = { stem }
  if (options && options.length > 0) params.options = options
  if (answer) params.answer = answer
  const res = await api.post('/ai/generate-explanation', null, { params })
  return res.data
}

export async function aiAnalyzeStats(): Promise<{ analysis: string }> {
  const res = await api.post('/ai/analyze-stats')
  return res.data
}

export async function aiSummarizeLearning(questionIds?: number[]): Promise<{ summary: string }> {
  const params: Record<string, any> = {}
  if (questionIds && questionIds.length > 0) params.question_ids = questionIds
  const res = await api.post('/ai/summarize-learning', null, { params })
  return res.data
}

export async function aiStatus(): Promise<{ configured: boolean }> {
  const res = await api.get('/ai/status')
  return res.data
}

export async function exportPdf(params?: {
  category?: string
  type?: string
  search?: string
  question_ids?: string
}): Promise<void> {
  const res = await api.get('/export/pdf', {
    responseType: 'blob',
    params: params,
  })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(res.data)
  link.download = '题目集.pdf'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(link.href)
}

// === Import APIs ===
export async function importDocx(file: File): Promise<ImportResult> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post('/import/docx', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

export async function importXlsx(file: File): Promise<ImportResult> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post('/import/xlsx', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

export async function importPdf(file: File): Promise<ImportResult> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post('/import/pdf', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

// === Study Plan APIs ===
export async function getPlansByDate(date: string): Promise<{ date: string; items: StudyPlan[]; stats: StudyPlanStats }> {
  const res = await api.get(`/plans/${date}`)
  return res.data
}

export async function getPlansForWeek(date: string): Promise<StudyPlanWeek[]> {
  const res = await api.get(`/plans/week/${date}`)
  return res.data
}

export async function createPlan(data: StudyPlanCreate): Promise<StudyPlan> {
  const res = await api.post('/plans', data)
  return res.data
}

export async function updatePlan(id: number, data: StudyPlanUpdate): Promise<StudyPlan> {
  const res = await api.put(`/plans/${id}`, data)
  return res.data
}

export async function togglePlan(id: number): Promise<StudyPlan> {
  const res = await api.patch(`/plans/${id}/toggle`)
  return res.data
}

export async function deletePlan(id: number): Promise<void> {
  await api.delete(`/plans/${id}`)
}
