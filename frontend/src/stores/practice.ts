import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import type { Question, BatchGradingResponse } from '@/types'
import { chapterApi } from '@/api'

export const usePracticeStore = defineStore('practice', () => {
  const questions = ref<Question[]>([])
  const currentIndex = ref(0)
  const answers = ref<Map<string, string | string[]>>(new Map())
  const gradingResult = ref<BatchGradingResponse | null>(null)
  const mode = ref<'chapter' | 'practice'>('chapter')
  const chapterId = ref<string>('')

  const currentQuestion = computed(() => questions.value[currentIndex.value] ?? null)
  const progress = computed(() => ({
    current: currentIndex.value + 1,
    total: questions.value.length,
  }))
  const isFirstQuestion = computed(() => currentIndex.value === 0)
  const isLastQuestion = computed(() => currentIndex.value >= questions.value.length - 1)

  function setQuestions(qs: Question[]) {
    questions.value = qs
    answers.value = new Map()
    currentIndex.value = 0
    gradingResult.value = null
  }

  function setAnswer(questionId: string, answer: string | string[]) {
    answers.value.set(questionId, answer)
  }

  function getAnswer(questionId: string): string | string[] | undefined {
    return answers.value.get(questionId)
  }

  function next() {
    if (currentIndex.value < questions.value.length - 1) {
      currentIndex.value++
    }
  }

  function prev() {
    if (currentIndex.value > 0) {
      currentIndex.value--
    }
  }

  function jumpTo(index: number) {
    if (index >= 0 && index < questions.value.length) {
      currentIndex.value = index
    }
  }

  async function submitChapter(chId: string) {
    const subs = questions.value
      .filter(q => answers.value.has(q.id))
      .map(q => ({
        question_id: q.id,
        user_answer: answers.value.get(q.id)!,
      }))
    gradingResult.value = await chapterApi.submit(chId, subs)
    return gradingResult.value
  }

  function reset() {
    questions.value = []
    currentIndex.value = 0
    answers.value = new Map()
    gradingResult.value = null
  }

  return {
    questions, currentIndex, answers, gradingResult, mode, chapterId,
    currentQuestion, progress, isFirstQuestion, isLastQuestion,
    setQuestions, setAnswer, getAnswer, next, prev, jumpTo, submitChapter, reset,
  }
})
