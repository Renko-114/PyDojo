<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="sidebar-logo">PyDojo</div>
      <nav class="sidebar-nav">
        <router-link to="/">章节练习</router-link>
        <router-link to="/practice">随机练习</router-link>
      </nav>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
</script>
