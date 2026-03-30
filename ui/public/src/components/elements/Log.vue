<template>
  <XGrid columns="auto 1fr auto" column-gap="1.6rem">
    <div class="log-icon">
      <span class="material-icons">add</span>
    </div>
    <XFlex gap="0.8rem" align-cross="center">
      <X type="h5" bold>
        Chad Beaulac
      </X>
      <X type="p3" color="tertiary">
        19 hours ago
      </X>
    </XFlex>
    <X class="log-text">
      Created the lead. Created the lead. Created the lead. Created the lead. Created the lead. Created the lead.
    </X>
  </XGrid>
</template>

<script setup lang="ts">
import XGrid from '@/components/gds/elements/XGrid.vue';
import XFlex from '@/components/gds/elements/XFlex.vue';
import X from '@/components/gds/elements/X.vue';
</script>

<style scoped lang="scss">
.log-icon {
  width: 4.8rem;
  padding: 1.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  grid-row: 1 / 3;
  align-self: start;
  background-color: var(--primary-bg);
  border-radius: 50%;
  .material-icons {
    color: var(--primary-base);
  }
}

.log-text {
  align-self: start;
  grid-column: 2 / -1;
}
</style>
