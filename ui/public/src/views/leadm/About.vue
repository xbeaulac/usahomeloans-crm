<script lang="ts" setup>
import CodeSnippet from '@/components/CodeSnippet.vue';
import {decode} from '@auth0/auth0-spa-js/src/jwt';
import {useAuthStore} from '@/stores/auth';
import {storeToRefs} from 'pinia';

const store = useAuthStore();
const {user, accessToken} = storeToRefs(store);
const code = user ? JSON.stringify(user, null, 2) : '';
const auth = accessToken
  ? JSON.stringify(decode(accessToken.value), null, 2)
  : '';
</script>

<template>
  <div class="flex flex-col">
    <p class="text-base text-ui-900">Token Info</p>
    <div v-if="user">
      <div>
        <img
          :src="user.picture"
          alt="Profile"
          class="rounded d-block img-thumbnail"
        >
        <div>
          <h2>{{ user.name }}</h2>
          <h3>{{ user.email }}</h3>
        </div>
      </div>
      <div v-if="code">
        <CodeSnippet
          :code="code"
          title="Decoded ID Token"
        />
      </div>
      <div v-if="auth">
        <CodeSnippet
          :code="auth"
          title="Decoded Auth Token"
        />
      </div>
    </div>
  </div>
</template>
