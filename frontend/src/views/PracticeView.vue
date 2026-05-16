<template>
  <div>
    <div class="page-header">
      <h1>随机练习</h1>
      <p>从全部章节随机抽取题目，跨章节检验知识掌握程度</p>
    </div>
    <div class="page-body">
      <!-- 设置界面 -->
      <div v-if="!started" class="card practice-setup">
        <h2 style="margin-bottom: 20px;">练习设置</h2>
        <div class="form-group">
          <label>题目数量（1-50）</label>
          <input v-model.number="count" type="number" min="1" max="50" class="text-input" style="width: 120px;" />
        </div>
        <div class="form-group">
          <label>题型选择（不选则全部）</label>
          <div class="type-checkboxes">
            <label class="type-check">
              <input type="checkbox" value="single_choice" v-model="selectedTypes" />
              选择题
            </label>
            <label class="type-check">
              <input type="checkbox" value="true_false" v-model="selectedTypes" />
              判断题
            </label>
            <label class="type-check">
              <input type="checkbox" value="fill_blank" v-model="selectedTypes" />
              填空题
            </label>
            <label class="type-check">
              <input type="checkbox" value="short_answer" v-model="selectedTypes" />
              简答题
            </label>
            <label class="type-check">
              <input type="checkbox" value="coding" v-model="selectedTypes" />
              编程题
            </label>
          </div>
        </div>
        <button class="btn btn-primary" style="width: 100%; margin-top: 16px;" @click="startPractice" :disabled="loading">
          {{ loading ? '加载中...' : '开始练习' }}
        </button>
      </div>

      <!-- 答题界面（复用 QuizView 逻辑） -->
      <template v-else-if="store.currentQuestion">
        <div class="quiz-container">
          <div class="quiz-progress">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: (store.progress.current / store.progress.total * 100) + '%' }"></div>
            </div>
            <div class="progress-text">
              第 {{ store.progress.current }} / {{ store.progress.total }} 题
              <span style="margin-left: 10px;">{{ typeLabel(store.currentQuestion.type) }}</span>
            </div>
          </div>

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

          <div class="card question-card">
            <div class="question-stem">{{ store.currentQuestion.stem }}</div>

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

            <div v-else-if="store.currentQuestion.type === 'true_false'" class="tf-toggle">
              <button
                class="tf-btn"
                :class="{ 'selected-true': tfAnswer === 'true' }"
                @click="tfAnswer = 'true'"
              >正确 ✓</button>
              <button
                class="tf-btn"
                :class="{ 'selected-false': tfAnswer === 'false' }"
                @click="tfAnswer = 'false'"
              >错误 ✗</button>
            </div>

            <div v-else-if="store.currentQuestion.type === 'fill_blank'">
              <input v-model="textAnswer" class="text-input" placeholder="请输入答案" @input="onTextChange" />
            </div>

            <div v-else-if="store.currentQuestion.type === 'short_answer'">
              <textarea v-model="textAnswer" class="text-area" placeholder="请输入你的回答..." @input="onTextChange"></textarea>
            </div>

            <div v-else-if="store.currentQuestion.type === 'coding'">
              <textarea v-model="textAnswer" class="text-area code-area" placeholder="请输入你的 Python 代码..." @input="onTextChange"></textarea>
            </div>
          </div>

          <div class="quiz-nav">
            <button class="btn btn-outline" :disabled="store.isFirstQuestion" @click="store.prev()">上一题</button>
            <span style="font-size: 13px; color: var(--gray-500);">{{ answeredCount }} / {{ store.questions.length }} 已作答</span>
            <button
              v-if="!store.isLastQuestion"
              class="btn btn-primary"
              @click="store.next()"
            >下一题</button>
            <button
              v-else
              class="btn btn-success"
              :disabled="submitting"
              @click="submitPractice"
            >{{ submitting ? '提交中...' : '提交答案' }}</button>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { usePracticeStore } from '@/stores/practice'
import { practiceApi } from '@/api'

const router = useRouter()
const store = usePracticeStore()

const started = ref(false)
const loading = ref(false)
const submitting = ref(false)
const count = ref(10)
const selectedTypes = ref<string[]>([])
const choiceAnswers = ref<string[]>([])
const tfAnswer = ref('')
const textAnswer = ref('')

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
  let c = 0
  for (const q of store.questions) {
    if (store.getAnswer(q.id) !== undefined) c++
  }
  return c
})

function typeLabel(type: string): string {
  const map: Record<string, string> = {
    single_choice: '选择题', true_false: '判断题', fill_blank: '填空题',
    short_answer: '简答题', coding: '编程题',
  }
  return map[type] || type
}

async function startPractice() {
  loading.value = true
  try {
    const questions = await practiceApi.random(count.value, selectedTypes.value.length > 0 ? selectedTypes.value : undefined)
    store.setQuestions(questions)
    store.mode = 'practice'
    store.chapterId = ''
    started.value = true
    syncUI()
  } finally {
    loading.value = false
  }
}

async function submitPractice() {
  submitting.value = true
  try {
    const subs = store.questions
      .filter(q => store.getAnswer(q.id) !== undefined)
      .map(q => ({ question_id: q.id, user_answer: store.getAnswer(q.id)! }))
    store.gradingResult = await practiceApi.submit(subs)
    router.push('/practice/result')
  } finally {
    submitting.value = false
  }
}
</script>
