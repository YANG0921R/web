export interface Question {
  id: number
  type: 'single' | 'multiple' | 'judge' | 'fill' | 'essay'
  category: string
  stem: string
  options: string[]
  answer: string
  explanation: string
  mastery: number
  is_wrong: boolean
  practiced: boolean
  created_at: string
}

export interface QuestionCreate {
  type: string
  category: string
  stem: string
  options: string[]
  answer: string
  explanation: string
}

export interface QuestionUpdate {
  type?: string
  category?: string
  stem?: string
  options?: string[]
  answer?: string
  explanation?: string
  mastery?: number
  practiced?: boolean
}

export interface PaginatedQuestions {
  items: Question[]
  total: number
  page: number
  page_size: number
}

export interface Category {
  name: string
}

export interface PracticeConfig {
  category: string
  type: string
  count: string
  scope: string
}

export interface PracticeQuestion {
  id: number
  type: string
  category: string
  stem: string
  options: string[]
  mastery: number
}

export interface PracticeResult {
  total: number
  correct: number
  incorrect: number
  score: number
  details: {
    question_id: number
    correct_answer: string
    user_answer: string
    is_correct: boolean
    mastery_before: number
    mastery_after: number
  }[]
  streak: number
}

export interface StatsOverview {
  total_questions: number
  wrong_questions: number
  practiced_count: number
  mastered_count: number
  mastery_percent: number
  streak: number
}

export interface DistributionItem {
  label: string
  count: number
}

export interface StatsDistribution {
  category_distribution: DistributionItem[]
  mastery_distribution: DistributionItem[]
}

export interface OcrQuestion {
  stem: string
  options: string[]
  answer: string
  explanation: string
  question_type?: string
}

export interface OcrParsedResult {
  stem?: string
  options?: string[]
  answer?: string
  explanation?: string
  question_type?: string
  questions?: OcrQuestion[]
  count?: number
  tables?: string[][]
}

export interface OcrResult {
  text: string
  parsed: OcrParsedResult
  image_url: string
}

// 导入相关
export interface ImportResult {
  items: QuestionCreate[]
  count: number
}

// 学习计划相关
export interface StudyPlan {
  id: number
  date: string
  title: string
  description: string
  completed: boolean
  created_at: string | null
}

export interface StudyPlanCreate {
  date: string
  title: string
  description?: string
}

export interface StudyPlanUpdate {
  title?: string
  description?: string
  completed?: boolean
}

export interface StudyPlanDay {
  date: string
  items: StudyPlan[]
  total: number
  completed: number
  percent?: number
}

export interface StudyPlanWeek {
  date: string
  items: StudyPlan[]
  total: number
  completed: number
}

export interface StudyPlanStats {
  total: number
  completed: number
  percent: number
}
