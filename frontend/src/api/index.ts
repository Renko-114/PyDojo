import axios from 'axios'
import type { ChapterSummary, ChapterDetail, Question, BatchGradingResponse, AnswerSubmission } from '@/types'

const api = axios.create({ baseURL: '/api' })

export const chapterApi = {
  list: () => api.get<ChapterSummary[]>('/chapters').then(r => r.data),
  get: (id: string) => api.get<ChapterDetail>(`/chapters/${id}`).then(r => r.data),
  getAnswers: (id: string) => api.get(`/chapters/${id}/answers`).then(r => r.data),
  submit: (id: string, answers: AnswerSubmission[]) =>
    api.post<BatchGradingResponse>(`/chapters/${id}/submit`, { answers }).then(r => r.data),
}

export const practiceApi = {
  random: (count: number, types?: string[]) =>
    api.get<Question[]>('/practice/random', { params: { count, types: types?.join(',') } }).then(r => r.data),
  submit: (answers: AnswerSubmission[]) =>
    api.post<BatchGradingResponse>('/practice/submit', { answers }).then(r => r.data),
}
