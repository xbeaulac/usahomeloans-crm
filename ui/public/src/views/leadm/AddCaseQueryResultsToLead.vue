<template>
  <span class="material-icons"
        @click.stop="modalStore.hideModal('addLeadCaseQueryResult')">close</span>
</template>

<script setup lang="ts">
import {useModalStore} from '@/stores/modal';

const modalStore = useModalStore();
</script>

<style>
</style>


