<template>
  <div
    v-if="store.uniqueViewerNames.length > 0"
    class="invoiceViewers"
  >
    <Popper
      :class="theme"
      :hover="true"
      arrow
      offset-distance="5"
      style="cursor: default"
    >
      <div>
        <span class="material-icons-outlined">visibility</span><span>{{
          store.uniqueViewerNames.length
        }}</span>
      </div>
      <template #content>
        <div class="popper-content">
          <ul class="viewer-list">
            <li
              v-for="(item, index) in store.uniqueViewerNames"
              :key="item"
              :data-index="index"
            >
              {{ item }}
            </li>
          </ul>
        </div>
      </template>
    </Popper>
  </div>
</template>

<script lang="ts" setup>
import Popper from 'vue3-popper';
import {useInvoiceStore} from '@/stores/lead';

const store = useInvoiceStore();
const theme = 'light';
</script>

<style lang="scss" scoped>
.invoiceViewers {
  display: inline-block;
  margin-right: 20px;
  margin-left: 20px;
  vertical-align: middle;
}

.popper-content {
  display: grid;
  grid-template-columns: 1fr;
  min-height: 4rem;
  cursor: default;
}

.viewer-list {
  list-style: none;
  padding: 0;

  li {
    padding: 0.3rem;
    margin: 0;
    font-size: 1.5rem;
  }

  li:hover {
    color: #007fe6;
  }
}
</style>
