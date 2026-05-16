<template>
  <div>
    <div class="page-header">
      <router-link :to="`/chapter/${chapterId}`">← 返回章节</router-link>
      <h1>{{ chapterTitle }}</h1>
    </div>
    <div class="page-body">
      <div v-if="loading" class="empty-state"><p>加载中...</p></div>
      <template v-else-if="store.currentQuestion">
        <div class="quiz-container">
          <!-- 进度 -->
          <div class="quiz-progress">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: (store.progress.current / store.progress.total * 100) + '%' }"></div>
            </div>
            <div class="progress-text">
              第 {{ store.progress.current }} / {{ store.progress.total }} 题
            </div>
          </div>

          <!-- 题目导航按钮 -->
          <div class="question-nav-grid">
            <button
              v-for="(q, idx) in store.questions"
              :key="q.id"
              class="q-nav-btn"
              :class="{
                active: idx === store.currentIndex,
                answered: store.getAnswer(q.id) !== undefined
              }"
              @click="store.jumpTo(idx)"
            >
              {{ idx + 1 }}
            </button>
          </div>

          <!-- 题目卡片 -->
          <div class="card question-card">
            <div class="question-stem">{{ store.currentQuestion.stem }}</div>

            <!-- 选择题 -->
            <div v-if="store.currentQuestion.type === 'single_choice'" class="choice-list">
              <label
                v-for="opt in store.currentQuestion.choices"
                :key="opt.label"
                class="choice-item"
                :class="{ selected: isChoiceSelected(opt.label) }"
              >
                <input
                  :type="store.currentQuestion.is_multi_select ? 'checkbox' : 'radio'"
                  :name="'q-' + store.currentQuestion.id"
                  :value="opt.label"
                  :checked="isChoiceSelected(opt.label)"
                  @change="toggleChoice(opt.label)"
                />
                <span class="choice-label">{{ opt.label }}</span>
                <span>{{ opt.text }}</span>
              </label>
            </div>

            <!-- 判断题 -->
            <div v-else-if="store.currentQuestion.type === 'true_false'" class="tf-toggle">
              <button
                class="tf-btn"
                :class="{ 'selected-true': tfAnswer === 'true' }"
                @click="tfAnswer = 'true'"
              >
                正确 ✓
              </button>
              <button
                class="tf-btn"
                :class="{ 'selected-false': tfAnswer === 'false' }"
                @click="tfAnswer = 'false'"
              >
                错误 ✗
              </button>
            </div>

            <!-- 填空题 -->
            <div v-else-if="store.currentQuestion.type === 'fill_blank'">
              <input
                v-model="textAnswer"
                class="text-input"
                placeholder="请输入答案"
                @input="onTextChange"
              />
            </div>

            <!-- 简答题 -->
            <div v-else-if="store.currentQuestion.type === 'short_answer'">
              <textarea
                v-model="textAnswer"
                class="text-area"
                placeholder="请输入你的回答..."
                @input="onTextChange"
              ></textarea>
            </div>

            <!-- 编程题 -->
            <div v-else-if="store.currentQuestion.type === 'coding'">
              <textarea
                v-model="textAnswer"
                class="text-area code-area"
                placeholder="请输入你的 Python 代码..."
                @input="onTextChange"
              ></textarea>
            </div>
          </div>

          <!-- 导航按钮 -->
          <div class="quiz-nav">
            <button class="btn btn-outline" :disabled="store.isFirstQuestion" @click="store.prev()">
              上一题
            </button>
            <div>
              <span style="font-size: 13px; color: var(--gray-500); margin-right: 10px;">
                {{ answeredCount }} / {{ store.questions.length }} 已作答
              </span>
            </div>
            <button
              v-if="!store.isLastQuestion"
              class="btn btn-primary"
              @click="store.next()"
            >
              下一题
            </button>
            <button
              v-else
              class="btn btn-success"
              :disabled="submitting"
              @click="submitAnswers"
            >
              {{ submitting ? '提交中...' : '提交答案' }}
            </button>
          </div>
        </div>
      </template>
      <div v-else class="empty-state"><h3>没有题目</h3></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePracticeStore } from '@/stores/practice'
import { chapterApi } from '@/api'

const route = useRoute()
const router = useRouter()
const store = usePracticeStore()

const chapterId = route.params.id as string
const chapterTitle = ref('')
const loading = ref(true)
const submitting = ref(false)
const choiceAnswers = ref<string[]>([])
const tfAnswer = ref<string>('')
const textAnswer = ref<string>('')

// 当前题目变化时，同步已保存的答案到 UI
watch(() => store.currentIndex, syncUI)
watch(() => store.currentQuestion?.id, syncUI)

function syncUI() {
  const q = store.currentQuestion
  if (!q) return

  const saved = store.getAnswer(q.id)
  if (q.type === 'single_choice') {
    choiceAnswers.value = Array.isArray(saved) ? saved : (saved ? [saved] : [])
  } else if (q.type === 'true_false') {
    tfAnswer.value = typeof saved === 'string' ? saved : ''
  } else {
    textAnswer.value = typeof saved === 'string' ? saved : ''
  }
}

function isChoiceSelected(label: string): boolean {
  return choiceAnswers.value.includes(label)
}

function toggleChoice(label: string) {
  const q = store.currentQuestion
  if (!q) return
  if (q.is_multi_select) {
    const idx = choiceAnswers.value.indexOf(label)
    if (idx >= 0) choiceAnswers.value.splice(idx, 1)
    else choiceAnswers.value.push(label)
  } else {
    choiceAnswers.value = [label]
  }
  store.setAnswer(q.id, q.is_multi_select ? [...choiceAnswers.value] : choiceAnswers.value)
}

// 判断题选择时自动保存
watch(tfAnswer, (val) => {
  const q = store.currentQuestion
  if (q?.type === 'true_false') store.setAnswer(q.id, val)
})

function onTextChange() {
  const q = store.currentQuestion
  if (q && (q.type === 'fill_blank' || q.type === 'short_answer' || q.type === 'coding')) {
    store.setAnswer(q.id, textAnswer.value)
  }
}

const answeredCount = computed(() => {
  let count = 0
  for (const q of store.questions) {
    if (store.getAnswer(q.id) !== undefined) count++
  }
  return count
})

onMounted(async () => {
  try {
    const chapter = await chapterApi.get(chapterId)
    chapterTitle.value = chapter.title

    // 按节筛选或全部题目
    const secFilter = route.query.section
    let allQuestions = chapter.sections.flatMap(s => s.questions)
    if (secFilter) {
      const order = Number(secFilter)
      const section = chapter.sections.find(s => s.order === order)
      if (section) allQuestions = section.questions
    }

    store.setQuestions(allQuestions)
    store.mode = 'chapter'
    store.chapterId = chapterId
    syncUI()
  } finally {
    loading.value = false
  }
})

async function submitAnswers() {
  submitting.value = true
  try {
    await store.submitChapter(chapterId)
    router.push(`/chapter/${chapterId}/quiz/result`)
  } finally {
    submitting.value = false
  }
}
</script>
