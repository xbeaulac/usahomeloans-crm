<template>
  <component :is="tag" class="file-preview">
    <div class="text">
      {{ file.file.name }}
    </div>
    <div class="progress" style="height: 3.4em">
      <div
        class="progress-bar progress-bar-info text"
        role="progressbar"
        :aria-valuenow="file.percentage"
        aria-valuemin="0"
        aria-valuemax="100"
        :style="{ width: file.percentage + '%' }"
      >
        {{ file.percentage }}%
      </div>
    </div>
    <div
      class="material-icons-outlined delete-item"
      @click="$emit('remove', file)"
    >
      delete_forever
    </div>

    <div class="text">
      {{ file.message }}
    </div>
  </component>
</template>

<script setup>
defineProps({
  file: { type: Object, required: true },
  tag: { type: String, default: "li" },
});

defineEmits(["remove"]);
</script>

<style lang="scss">
.file-preview {
  width: 90%;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: row;
  align-items: stretch;
}

.delete-item {
  cursor: pointer;
}

.status-indicator {
  font-size: calc(0.75 * var(--size));
  bottom: 0.25rem;
  padding: 0 10px;
}

.loading-indicator {
  animation: pulse 1.5s linear 0s infinite;
  color: #000;
}

.success-indicator {
  background: #6c6;
  color: #040;
}

.failure-indicator {
  background: #933;
  color: #fff;
}

.progress {
  flex: 1;
}
</style>
