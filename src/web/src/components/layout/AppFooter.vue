<script setup lang="ts">
const currentYear = new Date().getFullYear()
</script>

<template>
  <a-layout-footer class="footer">
    <div class="footer-content">
      <span>双色球预测系统 © {{ currentYear }}</span>
      <span class="powered-by">
        Powered by <a
          href="https://blog.likegakki.com"
          target="_blank"
        >LIKEGAKKI</a>
      </span>
    </div>
  </a-layout-footer>
</template>

<style scoped>
.footer {
  background: #f0f2f5;
  text-align: center;
  padding: 24px 50px;
}

.footer-content {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 24px;
  color: rgba(0, 0, 0, 0.45);
}

.powered-by a {
  color: #1890ff;

  text-decoration: none;
}

.powered-by a:hover {
  text-decoration: underline;
}
</style>
