<template>
  <figure
    v-if="inv"
    id="graph"
    ref="graph"
  >
    <div class="controls">
      <div
        class="zoom-in"
        @click="zoomIn"
      >
        <span
          class="material-icons-outlined"
          title="Zoom In"
        >zoom_in</span>
      </div>
      <div
        class="zoom-out"
        @click="zoomOut"
      >
        <span
          class="material-icons-outlined"
          title="Zoom Out"
        >zoom_out</span>
      </div>
    </div>
  </figure>
</template>

<script lang="ts" setup>
import {dataToSfnGraph} from '@/components/sfn/graph-types';
import {SfnDiagram} from '@/components/sfn/sfnGraph';
import type {InvoiceDto} from '@/types/general';
import {useInvoiceStore} from '@/stores/lead';
import {storeToRefs} from 'pinia';
import {onMounted, ref, watch} from 'vue';

const invoiceStore = useInvoiceStore();
const {invoiceSfn} = storeToRefs(invoiceStore);

const props = defineProps<{
  inv: InvoiceDto;
}>();
const graph = ref<HTMLElement | null>(null);

let diagram: SfnDiagram;

const zoomIn = () => {
  diagram?.zoomIn();
};
const zoomOut = () => {
  diagram?.zoomOut();
};

onMounted(() => {
  invoiceStore.getSfnInfo(props.inv.id);
  diagram = new SfnDiagram({
    container: '#graph',
    width: graph.value?.offsetWidth,
    height: graph.value?.offsetHeight,
  });

  watch(
    invoiceSfn,
    (sfn) => {
      // console.log({sfn});
      if (!sfn) {
        return;
      }
      diagram.initGraph(dataToSfnGraph(sfn));
    },
    {immediate: true}
  );
});
</script>

<style lang="scss">
@import "@/assets/css/components/sfn-graph.scss";
</style>
