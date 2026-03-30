<template>
  <div class="flex">
    <div v-if="usernames.length >= 1" class="p-0.5">
      <XAvatar :username="usernames[0]" :dot="false" />
    </div>
    <div
      v-if="usernames.length >= 2"
      class="p-0.5 z-[1] bg-ui-100 rounded-full -ml-3"
    >
      <XAvatar :username="usernames[1]" :dot="false" />
    </div>
    <div
      v-if="usernames.length >= 3"
      class="p-0.5 z-[2] bg-ui-100 rounded-full -ml-3"
    >
      <XAvatar :username="usernames[2]" :dot="false" />
    </div>
    <div
      v-if="usernames.length >= 4"
      class="p-0.5 z-[3] bg-ui-100 rounded-full -ml-3"
    >
      <div
        class="relative h-10 w-10 flex justify-center items-center bg-ui-100 border border-solid border-ui-300 rounded-full"
      >
        <p class="text-ui-800 pt-px">+{{ usernames.length - 3 }}</p>
      </div>
    </div>
  </div>
</template>
<script setup lang="ts">
import XAvatar from '@/components/gds2/XAvatar.vue';

interface Props {
  usernames: string[];
}

defineProps<Props>();
</script>
