<template>
  <div class="search-container">
    <form @submit.prevent>
      <input
        id="global-search"
        v-model="store.userInput"
        :class="{ search: true, show: true, busy: busy }"
        :disabled="busy"
        type="search"
        name="q"
        placeholder="Search"
        @change.prevent="store.doSearch()"
      />
    </form>
  </div>
</template>

<script setup lang="ts">
import { useSearchStore } from "@/stores/search";

const store = useSearchStore();
const busy = store.isBusy();
</script>

<style scoped lang="scss">
@import "@/assets/css/components/universal-search.scss";
</style>
