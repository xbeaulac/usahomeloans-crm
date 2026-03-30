<template>
  <!-- 400 x 400 -->
  <div
    v-if="numInvoices > 0"
    style="cursor: pointer"
  >
    <DoughnutChart v-bind="doughnutChartProps"/>
  </div>

  <div
    v-else
    class="no-chart"
  >
    <p>
      System contains no invoices. Add invoices
      <button
        class="btn-primary"
        @click.stop="openInvoiceUpload()"
      >
        here
      </button>
    </p>
  </div>
</template>

<script lang="ts" setup>
import type {Ref} from 'vue';
import {ref} from 'vue';
import {useInvoiceStore} from '@/stores/lead';

import {DoughnutChart, useDoughnutChart} from 'vue-chart-3';
import type {
  ActiveElement,
  ChartData,
  ChartEvent,
  ChartOptions,
} from 'chart.js';
import {Chart, registerables} from 'chart.js';
import {
  type InvoiceState,
  InvoiceStateList,
  InvoiceStateToColor,
} from '@/types/general';
import {storeToRefs} from 'pinia';
import router from '@/router';

Chart.register(...registerables);

const invoiceStore = useInvoiceStore();
const {chartInvoiceStats, chartStatsLabels, numInvoices} =
  storeToRefs(invoiceStore);

const openInvoiceUpload = () => {
  router.push({name: 'InvoiceUpload'});
};

Chart.defaults.color = '#393b41';

const chartData: ChartData<'doughnut', Ref<number[]>, string> = {
  labels: chartStatsLabels.value,
  datasets: [
    {
      data: chartInvoiceStats,
      backgroundColor: InvoiceStateList.map(
        (s: InvoiceState) => InvoiceStateToColor[s] || '#333333'
      ),
    },
  ],
};
console.log(chartData);
const setFilter = (label: string): void => {
  if (!label) {
    invoiceStore.filter = {};
  } else {
    invoiceStore.filter.state = label;
  }
  router.replace({name: 'Invoices'});
};
const options: ChartOptions<'doughnut'> = {
  plugins: {
    legend: {
      position: 'bottom',
    },
    title: {
      display: true,
      color: '#393b41',
      text: 'Current Invoice Status',
    },
  },
  responsive: true,
  maintainAspectRatio: false,
  onClick: (event: ChartEvent, elements: ActiveElement[], chart: Chart) => {
    console.log({event, elements, chart});
    if (
      !chart.config.data.labels?.length ||
      !elements.length ||
      !chart.config.data.labels[elements[0].index]
    ) {
      setFilter('');
      return;
    }
    let label = chart.config.data.labels[elements[0].index] as string;
    label = label.split(' ')[0].toLowerCase();
    if (invoiceStore.filter.state === label) {
      setFilter('');
      return;
    }
    setFilter(label);
  },
};
//{responsive: true, maintainAspectRatio: false, onClick:this.handle}
const {doughnutChartProps} = useDoughnutChart({
  chartData: ref(chartData),
  options,
  cssClasses: 'text',
});
</script>

<style scoped>
.no-chart {
  margin: 200px;
  cursor: default;
  font-size: 2rem;
  font-weight: 600;
}
</style>
