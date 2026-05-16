import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'),
    },
    {
      path: '/chapter/:id',
      name: 'chapter',
      component: () => import('@/views/ChapterView.vue'),
    },
    {
      path: '/chapter/:id/quiz',
      name: 'quiz',
      component: () => import('@/views/QuizView.vue'),
    },
    {
      path: '/chapter/:id/quiz/result',
      name: 'quiz-result',
      component: () => import('@/views/ResultView.vue'),
    },
    {
      path: '/practice',
      name: 'practice',
      component: () => import('@/views/PracticeView.vue'),
    },
    {
      path: '/practice/result',
      name: 'practice-result',
      component: () => import('@/views/ResultView.vue'),
    },
  ],
})

export default router
