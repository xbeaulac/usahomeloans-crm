<template>
  <!-- 400 x 400 -->
  <div
    v-if="numPfas > 0"
    style="cursor: pointer"
  >
    <DoughnutChart v-bind="doughnutChartProps" />
  </div>

  <div
    v-else
    class="no-chart"
  >
    <p>
      System contains no PFAs
    </p>
  </div>
</template>

<script lang="ts" setup>
import type {Ref} from 'vue';
import {ref} from 'vue';
import {useLeadStore} from '@/stores/leadStore';

import {DoughnutChart, useDoughnutChart} from 'vue-chart-3';
import type {
  ActiveElement,
  ChartData,
  ChartEvent,
  ChartOptions,
} from 'chart.js';
import {Chart, registerables} from 'chart.js';


import {storeToRefs} from 'pinia';
import router from '@/router';
import {LeadState, LeadStateList, LeadStateToColor} from '@/types/lead-types';

Chart.register(...registerables);

const pfaStore = useLeadStore();
const {chartPfaStats, chartStatsLabels, numPfas} =
  storeToRefs(pfaStore);

Chart.defaults.color = '#393b41';

const chartData: ChartData<'doughnut', Ref<number[]>, string> = {
  labels: chartStatsLabels.value,
  datasets: [
    {
      data: chartPfaStats,
      backgroundColor: LeadStateList.map(
        (s: LeadState) => LeadStateToColor[s] || '#333333'
      ),
    },
  ],
};
console.log(chartData);
const setFilter = (label: string): void => {
  if (!label) {
    pfaStore.filter = {};
  } else {
    pfaStore.filter.state = label;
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
      text: 'PFA Status',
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
    if (pfaStore.filter.state === label) {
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
