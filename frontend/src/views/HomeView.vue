<template>
  <div>
    <div class="page-header">
      <h1>章节练习</h1>
      <p>选择一个章节开始刷题，共 10 章 376 道练习题</p>
    </div>
    <div class="page-body">
      <div v-if="loading" class="empty-state"><p>加载中...</p></div>
      <div v-else class="chapter-grid">
        <div
          v-for="ch in chapters"
          :key="ch.id"
          class="card chapter-card"
          @click="$router.push(`/chapter/${ch.id}`)"
        >
          <h3>{{ ch.order }}. {{ ch.title }}</h3>
          <div class="badges">
            <span v-if="ch.question_counts.single_choice" class="badge badge-choice">
              选择 {{ ch.question_counts.single_choice }}
            </span>
            <span v-if="ch.question_counts.true_false" class="badge badge-tf">
              判断 {{ ch.question_counts.true_false }}
            </span>
            <span v-if="ch.question_counts.fill_blank" class="badge badge-fill">
              填空 {{ ch.question_counts.fill_blank }}
            </span>
            <span v-if="ch.question_counts.short_answer" class="badge badge-short">
              简答 {{ ch.question_counts.short_answer }}
            </span>
            <span v-if="ch.question_counts.coding" class="badge badge-coding">
              编程 {{ ch.question_counts.coding }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { chapterApi } from '@/api'
import type { ChapterSummary } from '@/types'

const chapters = ref<ChapterSummary[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    chapters.value = await chapterApi.list()
  } finally {
    loading.value = false
  }
})
</script>
