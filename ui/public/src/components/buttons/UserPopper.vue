<template>
  <div v-if="user">
    <img
      v-if="
        user.picture && user.picture !== 'https://en.gravatar.com/avatar.png'
      "
      :alt="user.given_name"
      :src="user.picture"
      :title="user.given_name"
      class="profile-pic img-thumbnail"
    >
    <span
      v-else
      :title="user.given_name"
      class="profile-pic img-thumbnail avatar-placeholder"
    >
      {{
        (user.given_name || "?")[0].toUpperCase() +
          (user.family_name || "?")[0].toUpperCase()
      }}
    </span>
  </div>
  <div v-else>
    <h2>User</h2>
  </div>
</template>

<script lang="ts" setup>
import {useAuthStore} from '@/stores/auth';
import {storeToRefs} from 'pinia';

const store = useAuthStore();
const {user} = storeToRefs(store);
</script>
<style lang="scss" scoped>
div:has(.profile-pic) {
  width: 4rem;
  height: 4rem;
}

.profile-pic {
  width: 4rem;
  height: 4rem;
  border-radius: var(--radius);
  cursor: pointer;
}

.avatar-placeholder {
  background: #0c63e4;
  color: white;
  font-weight: 500;
  font-size: 1.6rem;
  padding: 0.75rem 0;
  display: flex;
  justify-content: center;
  align-items: center;
}
</style>
