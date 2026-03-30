<template>
  <section class="usahl-main">
    <h1>Coming soon...</h1>
  </section>
</template>

<script lang="ts" setup>
</script>

<style lang="scss" scoped>
.usahl-main {
  width: 100vw;
  height: 100vh;
  background: url("@/assets/par0-splash.webp") no-repeat bottom;
  background-size: cover;

  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: center;
}

h1 {
  font-size: 6.4rem;
  letter-spacing: -0.1rem;
  line-height: 0.95;
  margin-bottom: 2.4rem;

    font-family: var(--serif);
    font-style: italic;
}
</style>
