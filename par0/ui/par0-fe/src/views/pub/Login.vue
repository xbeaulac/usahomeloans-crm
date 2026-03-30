<template>
  <!--  <div class="flex flex-col h-full justify-center">-->
  <!--    <h1 class="flex v-full justify-center text-xl">-->
  <!--      {{ app_name }}-->
  <!--      Authentication-->
  <!--    </h1>-->
  <div class="h-screen w-screen flex justify-center items-center bg-ui-200">
    <div
      class="flex flex-col w-96 bg-ui-100 rounded-lg p-6 transition shadow-xl"
    >
      <img
        class="h-12 w-12 min-w-12 self-center mb-10"
        alt="USA Home Loans Logo"
        src="@/assets/usahl-logo.webp"
      >
      <!--      <h1 class="text-sm text-ui-800 mb-6 self-center">-->
      <!--        Welcome to USA Home Loans-->
      <!--      </h1>-->
      <div v-if="is_error">
        Error: {{ message }}<br>
      </div>
      <form v-else method="POST" :action="login_url" @submit="formSubmit">
        <input type="hidden" name="session_id" :value="session_id">
        <div
          v-if="mfa_required"
          class="grid grid-rows-2 gap-y-6 items-center"
        >
          <div class="form-input col-span-2">
            <label for="mfa_code" class="form-label">MFA Code</label>
            <input
              id="mfa_code"
              v-model="mfa_code"
              name="mfa_code"
              class="input invalid:border-red-500 invalid:text-red-600"
              type="text"
              pattern="[0-9]*"
              required
              placeholder="6 Digit MFA code"
              maxlength="6"
              minlength="6"
              autofocus
              autocomplete="off"
              @keydown.enter.prevent="focusNextInput($event)"
              @blur="mfaDirty=true"
              @change="mfaDirty=true"
            >
          </div>
          <div class="col-span-2 flex flex-row-reverse">
            <BusyButton
              :busy="busy"
              :disabled="mfaFormDisabled"
              extra_classes="btn-primary"
            >
              Submit
            </BusyButton>
          </div>
        </div> <!-- mfa grid rows -->
        <div v-else class="flex flex-col gap-y-6 items-center">
          <div class="form-input">
            <label for="username" class="form-label">Username</label>
            <input
              id="username"
              v-model="email"
              name="username"
              class="input invalid:border-red-500 invalid:text-red-600"
              type="text"
              placeholder="Email address"
              maxlength="64"
              autofocus
              @keydown.enter.prevent="focusNextInput($event)"
              @blur="emailDirty=true"
              @change="emailDirty=true; updateRememberMe()"
            >
            <div v-if="emailError" class="text-red-500">
              {{ emailError }}
            </div>
          </div>
          <div class="form-input">
            <label for="password" class="form-label">Password</label>
            <div class="relative">
              <input
                id="password"
                v-model="password"
                name="password"
                class="input"
                :type="isShowingPassword ? 'text' : 'password'"
                required
                maxlength="64"
                minlength="8"
                @keydown.enter.prevent="focusNextInput($event)"
                @blur="passwordDirty=true"
                @change="passwordDirty=true"
              >
              <span
                class="btn absolute top-0 right-0 material-icons text-xl hover:cursor-pointer"
                @click.prevent="isShowingPassword = !isShowingPassword"
              >{{
                  isShowingPassword ? 'visibility_off' : 'visibility'
                }}</span>
            </div>
            <div v-if="passwordError" class="text-red-500">
              {{ passwordError }}
            </div>
          </div>
          <div class="form-toggle self-start">
            <input v-model="rememberMe" @change="updateRememberMe"
                   id="remember-me" type="checkbox" class="checkbox"
            >
            <label for="remember-me" class="form-label text-ui-800">
              Remember Username
            </label>
          </div>
          <BusyButton
            :busy="busy"
            :disabled="loginFormDisabled"
            extra_classes="btn-primary w-full"
          >
            Log in
          </BusyButton>
          <button class="btn btn-borderless btn-sm">Forgot Password?</button>
          <div class="w-full border-b border-solid border-ui-300"/>
          <div class="flex flex-col items-center">
            <p class="text-ui-800 text-sm">Don't have an account?</p>
            <button class="btn btn-borderless btn-sm" @click.prevent>
              Sign up
            </button>
          </div>
          <p class="text-xs text-ui-700 mt-3">Powered by PAR</p>
        </div> <!-- login grid rows -->
      </form>
    </div> <!-- card -->
  </div> <!-- flex-row -->
  <!--    </div> &lt;!&ndash; flex-col &ndash;&gt;-->
</template>

<script setup lang="ts">
import {
  focusNextInput, isLocal,
  validateEmail,
  validatePassword
} from '@/common/utils';
import BusyButton from '@/components/BusyButton.vue';
import { computed, onMounted, ref } from 'vue';

const rememberMe = ref(!!localStorage.getItem('rememberMe'));
const email = ref(localStorage.getItem('rememberMe') || (isLocal ? 'admin@par0.com' : ''));
const password = ref(isLocal ? 'W00tWOOT!' : '');
const mfa_code = ref('');
const session_id = ref('');
const state = ref('');
const is_error = ref(false);
const message = ref('');
const mfa_required = ref(false);
const login_url = ref('');
const busy = ref(false);
const isShowingPassword = ref(false);
const app_name = ref(import.meta.env.VITE_PAR0_AUDIENCE || '');
const mfaDirty = ref(false);
const emailDirty = ref(false);
const passwordDirty = ref(false)

const emailError = computed(() => {
  if (!emailDirty.value) return '';
  if (!validateEmail(email.value)) {
    return 'Invalid email';
  }
  return '';
});
const passwordError = computed(() => {
  if (!passwordDirty.value) return '';
  return validatePassword(password.value);
});
const loginFormDisabled = computed(() => !!(busy.value || emailError.value || passwordError.value || !emailDirty.value || !passwordDirty.value));

const mfaFormDisabled = computed(() => String(mfa_code.value).length !== 6);
const updateRememberMe = () => {
  localStorage.setItem('rememberMe', rememberMe.value ? email.value : '');
}
const formSubmit = () => {
  busy.value = true;
  return false
}
onMounted(() => {
  const urlParams = new URLSearchParams(window.location.search);
  session_id.value = urlParams.get('session_id') || '';
  mfa_required.value = (urlParams.get('mfa_required') || '0') === '1';
  is_error.value = (urlParams.get('error') || '0') === '1';
  message.value = urlParams.get('message') || '';
  state.value = urlParams.get('state') || '';
  if (isLocal) {
    login_url.value = `${import.meta.env.VITE_PAR0_API_BASE}/login`
  } else {
    login_url.value = `${import.meta.env.VITE_PAR0_SITE_BASE}/login`
  }
});


</script>
