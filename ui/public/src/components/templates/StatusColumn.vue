<template>
  <div
    v-if="!collapsed"
    class="status-column"
  >
    <div class="status-heading-container">
      <XButton
        icon="expand_more"
        icon-size="2.8rem"
        :icon-animate="false"
        @click="toggleCollapse"
      />
      <div class="tag-color" />
      <p class="text-md">
        New Lead
      </p>
    </div>
    <Lead
      v-for="n in 8"
      :key="n"
      :minimized="true"
    />
  </div>
  <div
    v-else
    class="status-column status-column-collapsed"
  >
    <XButton
      icon="chevron_right"
      icon-size="2.8rem"
      :icon-animate="false"
      @click="toggleCollapse"
    />
    <div class="tag-color" />
    <p class="text-md text-collapsed">
      New Lead
    </p>
  </div>
</template>

<script setup lang="ts">
import Lead from '@/components/elements/Lead.vue';
import XButton from '@/components/elements/XButton.vue';
import {ref} from 'vue';

const collapsed = ref(false);

const toggleCollapse = () => {
  collapsed.value = !collapsed.value;
};
</script>

<style scoped lang="scss">
@use "@/assets/css/global" as g;

.status-column {
  min-width: fit-content;
  border: g.$border g.$color-ui-grey04;
  //@include g.card(g.$s4 g.$s4, 0, g.$s4, none, none, g.$color-ui-grey05)
}

.status-column.status-column-collapsed {
  display: flex;
  flex-direction: column;
  gap: g.$s2;
  width: 6.26rem;
  height: auto;
  justify-content: flex-start;
  align-items: center;
  position: relative;
}

.text-md.text-collapsed {
  position: absolute;
  height: g.$t5;
  width: fit-content;
  white-space: nowrap;
  transform-origin: 0 0;
  transform: rotate(90deg) translate(g.$s16, -5.3rem);
}

.status-heading-container {
  display: flex;
  align-items: center;
  gap: g.$s2;
  width: 100%;
  padding-bottom: g.$s4;
  border-bottom: g.$border g.$color-ui-grey04;
}

.tag-color {
  height: g.$s4;
  width: g.$s4;
  background-color: g.$color-primary;
  border-radius: 50%;
}

.text-md {
  transform: translateY(0.1rem);
  line-height: 100%;
}

.icon {
  padding: 0;
  transform: translateY(0.1rem);
}
</style>
