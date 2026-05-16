<template>
  <div>
    <div class="page-header">
      <router-link to="/">← 返回章节列表</router-link>
      <h1>{{ chapter?.title || '加载中...' }}</h1>
      <p v-if="chapter">共 {{ chapter.total_questions }} 题</p>
    </div>
    <div class="page-body">
      <div v-if="loading" class="empty-state"><p>加载中...</p></div>
      <template v-else-if="chapter">
        <div style="margin-bottom: 16px">
          <button class="btn btn-primary" @click="startQuiz()">
            开始全部题目
          </button>
        </div>
        <div class="section-list">
          <div
            v-for="sec in chapter.sections"
            :key="sec.order"
            class="section-item"
            @click="startQuiz(sec.order)"
          >
            <span class="section-name">{{ sec.name }}</span>
            <span class="badge" :class="'badge-' + typeClass(sec.type)">
              {{ sec.questions.length }} 题
            </span>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { chapterApi } from '@/api'
import type { ChapterDetail } from '@/types'

const route = useRoute()
const router = useRouter()
const chapter = ref<ChapterDetail | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    chapter.value = await chapterApi.get(route.params.id as string)
  } finally {
    loading.value = false
  }
})

function startQuiz(sectionOrder?: number) {
  let query: Record<string, string> = {}
  if (sectionOrder) query.section = String(sectionOrder)
  router.push({ path: `/chapter/${route.params.id}/quiz`, query })
}

function typeClass(type: string): string {
  const map: Record<string, string> = {
    single_choice: 'choice', true_false: 'tf', fill_blank: 'fill',
    short_answer: 'short', coding: 'coding',
  }
  return map[type] || 'short'
}
</script>
