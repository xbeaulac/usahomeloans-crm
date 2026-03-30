<template>
  <div class="relative w-10 h-10 ml-3 justify-self-start align-middle">
    <div v-if="user">
      <img
        v-if="
          user.picture && user.picture !== 'https://en.gravatar.com/avatar.png'
        "
        :alt="user.given_name"
        :src="user.picture"
        :title="user.given_name"
        class="h-10 w-10 rounded-full"
      >
      <span
        v-else
        :title="user.given_name"
        class="h-10 w-10 rounded-full bg-primary-500 text-white font-medium text-base py-[7.5px] flex justify-center items-center"
      >
        {{
          (user.given_name || "?")[0].toUpperCase() +
            (user.family_name || "?")[0].toUpperCase()
        }}
      </span>
      <div class="absolute h-3 w-3 border-2 border-solid border-ui-200 rounded-full bg-green-500 bottom-0 right-0" />
    </div>
    <div v-else>
      <h2>User</h2>
    </div>
  </div>
</template>

<script lang="ts" setup>
import {useAuthStore} from '@/stores/auth';
import {storeToRefs} from 'pinia';
const authStore = useAuthStore();
const { user } = storeToRefs(authStore);
</script>
