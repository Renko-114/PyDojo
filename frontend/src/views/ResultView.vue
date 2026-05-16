<template>
  <div>
    <div class="page-header">
      <router-link :to="backLink">← {{ backText }}</router-link>
      <h1>答题结果</h1>
    </div>
    <div class="page-body">
      <div v-if="!result" class="empty-state"><p>暂无结果</p></div>
      <template v-else>
        <!-- 分数摘要 -->
        <div class="card result-summary">
          <div
            class="score-circle"
            :class="result.score >= 80 ? 'score-great' : result.score >= 60 ? 'score-good' : 'score-low'"
          >
            {{ result.score }}%
          </div>
          <p style="font-size: 16px; color: var(--gray-700);">
            自动判分：{{ result.correct }} / {{ result.total - result.manual_review }} 正确
            <span v-if="result.manual_review > 0" style="color: var(--warning);">
              · {{ result.manual_review }} 题需自评
            </span>
          </p>
        </div>

        <!-- 逐题结果 -->
        <div v-for="r in result.results" :key="r.question_id" class="result-item" :class="resultClass(r)">
          <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div style="flex: 1;">
              <strong>{{ getQuestionStem(r.question_id) }}</strong>
              <div v-if="r.explanation" style="margin-top: 8px; font-size: 13px; color: var(--gray-500);">
                解析：{{ r.explanation }}
              </div>
            </div>
            <div style="margin-left: 16px; text-align: right; white-space: nowrap;">
              <span v-if="r.correct === true" style="color: var(--success); font-weight: 600;">✓ 正确</span>
              <span v-else-if="r.correct === false" style="color: var(--danger); font-weight: 600;">✗ 错误</span>
              <span v-else style="color: var(--warning); font-weight: 600;">需自评</span>
            </div>
          </div>

          <!-- 用户答案 vs 正确答案 -->
          <div v-if="r.correct === false || r.correct === null" class="result-answer" style="margin-top: 12px;">
            <div>
              <span class="label">你的答案：</span>
              <span class="user-answer">{{ formatAnswer(r.user_answer) }}</span>
            </div>
            <div>
              <span class="label">参考答案：</span>
              <span class="correct-answer">{{ formatAnswer(r.correct_answer) }}</span>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { usePracticeStore } from '@/stores/practice'
import type { GradingResult } from '@/types'

const route = useRoute()
const store = usePracticeStore()
const result = computed(() => store.gradingResult)

const backLink = computed(() => {
  if (store.mode === 'chapter') return `/chapter/${store.chapterId}`
  return '/practice'
})

const backText = computed(() => {
  if (store.mode === 'chapter') return '返回章节'
  return '返回随机练习'
})

function getQuestionStem(qid: string): string {
  const q = store.questions.find(q => q.id === qid)
  return q ? q.stem.slice(0, 100) : qid
}

function resultClass(r: GradingResult): string {
  if (r.correct === true) return 'correct'
  if (r.correct === false) return 'wrong'
  return 'manual'
}

function formatAnswer(ans: unknown): string {
  if (Array.isArray(ans)) return ans.join(', ')
  if (typeof ans === 'string') return ans.length > 200 ? ans.slice(0, 200) + '...' : ans
  return String(ans ?? '')
}
</script>
