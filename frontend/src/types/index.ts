export type QuestionType = 'single_choice' | 'true_false' | 'fill_blank' | 'short_answer' | 'coding'

export interface Choice {
  label: string
  text: string
}

export interface Question {
  id: string
  type: QuestionType
  stem: string
  choices: Choice[]
  is_multi_select: boolean
  code_block?: string
  answer?: string | string[]
  explanation?: string
}

export interface Section {
  order: number
  name: string
  type: string
  questions: Question[]
}

export interface ChapterDetail {
  id: string
  title: string
  order: number
  total_questions: number
  sections: Section[]
}

export interface ChapterSummary {
  id: string
  title: string
  order: number
  question_counts: Record<string, number>
}

export interface GradingResult {
  question_id: string
  correct: boolean | null
  user_answer?: string | string[]
  correct_answer?: string | string[]
  explanation?: string
}

export interface BatchGradingResponse {
  total: number
  correct: number
  manual_review: number
  score: number
  results: GradingResult[]
}

export interface AnswerSubmission {
  question_id: string
  user_answer: string | string[]
}
