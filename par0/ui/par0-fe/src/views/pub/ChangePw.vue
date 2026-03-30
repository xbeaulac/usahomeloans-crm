<template>
  <div class="flex flex-col h-full justify-center">
    <div v-if="message" class="flex v-full justify-center text-xl mb-10">
      <div :class="{'text-red-500': is_error}">
        <span v-if="is_error">Error:</span>
        {{ message }}<br/>
      </div>
    </div>

    <h1 class="flex v-full justify-center text-xl">Change Password</h1>
    <div class="flex flex-row v-full justify-center">
      <div
        class="flex flex-col w-1/3 bg-ui-200 border border-ui-300 border-solid rounded-lg p-6 transition drop-shadow-md"
      >
        <div
          :class="{'grid-rows-3': session_id, 'grid-rows-4': !session_id}"
          class="grid gap-y-6 items-center"
        >
          <div v-if="!session_id" class="form-input col-span-2">
            <label for="username" class="form-label">Username</label>
            <input
              id="username"
              v-model="username"
              name="username"
              class="input"
              type="email"
              required
              maxlength="64"
              minlength="8"
              autofocus
              @keydown.enter.prevent="focusNextInput($event)"
            />
            <div v-if="emailError" class="text-red-500">{{ emailError }}
            </div>
          </div>

          <div class="form-input col-span-2">
            <label for="password" class="form-label">Current Password</label>
            <input
              id="password"
              v-model="password"
              name="password"
              class="input"
              type="password"
              required
              maxlength="64"
              minlength="8"
              @keydown.enter.prevent="focusNextInput($event)"
            />
            <div v-if="passwordError" class="text-red-500">{{ passwordError }}
            </div>
          </div>

          <div class="form-input col-span-2">
            <label for="password_new" class="form-label">New Password</label>
            <input
              id="password_new"
              v-model="password_new"
              name="password_new"
              class="input"
              type="password"
              required
              maxlength="64"
              minlength="8"
              @keydown.enter.prevent="focusNextInput($event)"
            />
            <div v-if="passwordNewError" class="text-red-500">
              {{ passwordNewError }}
            </div>
          </div>
          <div class="form-input col-span-2">
            <label for="password_confirm" class="form-label">
              Confirm Password
            </label>
            <input
              id="password_new"
              v-model="password_confirm"
              name="password_confirm"
              class="input"
              type="password"
              required
              maxlength="64"
              minlength="8"
              @keydown.enter.prevent="focusNextInput($event)"
            />
            <div v-if="passwordConfirmError" class="text-red-500">
              {{ passwordConfirmError }}
            </div>
          </div>
          <div class="col-span-2 flex flex-row-reverse">
            <BusyButton @click.stop="changePw" :busy="busy" :disabled="pwChangeFormDisabled">
              Change password
            </BusyButton>
          </div>
        </div> <!-- login grid rows -->
      </div> <!-- card -->
    </div> <!-- flex-row -->
  </div> <!-- flex-col -->
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '@/common/httpService';
import {
  focusNextInput,
  validateEmail,
  validatePassword
} from '@/common/utils';
import { computed, onMounted, ref } from 'vue';
import par0Service from '@/integration/par0Service';
import BusyButton from '@/components/BusyButton.vue';

const isLocal: boolean = (import.meta.env.VITE_IS_LOCAL || '').toLowerCase().trim() === 'true';

const password = ref(isLocal ? 'W00tWOOT!' : '');
const password_new = ref(isLocal ? 'Par0!Par0!' : '');
const password_confirm = ref(isLocal ? 'Par0!Par0!' : '');
const is_error = ref(false);
const message = ref('');
const username = ref('');
const busy = ref(false);
const session_id = ref('');
const app_name = ref('');

const emailError = computed(() => {
  if (session_id.value) return '';
  if (!validateEmail(username.value)) {
    return 'Invalid email';
  }
  return '';
});

const passwordError = computed(() => validatePassword(password.value));
const passwordNewError = computed(() => {
  const ret = validatePassword(password_new.value);
  if (ret) return ret;
  if (!passwordError.value && password_new.value.toLowerCase().includes(password.value.toLowerCase())) {
    return 'New password cant contain old password.';
  }
  return '';
});
const passwordConfirmError = computed(() => {
  if (password_confirm.value && password_confirm.value !== password_new.value) {
    return 'Password do not match;'
  }
  return '';
});

onMounted(() => {
  const urlParams = new URLSearchParams(window.location.search);
  is_error.value = (urlParams.get('error') || '0') === '1';
  username.value = (urlParams.get('username') || (isLocal ? 'admin@par0.com' : ''));
  session_id.value = urlParams.get('session_id') || '';
  app_name.value = urlParams.get('app_name') || '';
  par0Service.setAppName(app_name.value);
});

const evalPassword = () => {
  return password.value && password.value.length > 7;
};
const evalNewPassword = () => {
  return password_new.value &&
    !passwordError.value &&
    password_confirm.value &&
    !passwordNewError.value &&
    password_confirm.value &&
    !passwordConfirmError.value
};
const pwChangeFormDisabled = computed(() => {
  return busy.value || !(evalPassword() && evalNewPassword());
});

const changePw = () => {
  busy.value = true;
  message.value = '';
  is_error.value = false;

  par0Service.changePassword({
      session_id: session_id.value,
      username: username.value,
      password: password.value,
      password_new: password_new.value
    })
    .then((r => {
        console.log(r);
        if (r.data?.redirect) {
          return window.location.assign(`${import.meta.env.VITE_PAR0_API_BASE}/${r.data.redirect}`);
        }
        message.value = r.message || '';
        is_error.value = false;
        busy.value = false;
        password.value = '';
        password_new.value = '';
        password_confirm.value = '';
      })
    )
    .catch((e) => {
      message.value = getApiErrorMessage(e);
      is_error.value = true;
      busy.value = false
    });
}
</script>
