<template>
  <div class="flex flex-col h-full justify-center">

    <h1 class="flex v-full justify-center text-xl mb-3">Manage MFA</h1>

    <div v-if="message" class="flex v-full justify-center text-xl mb-5">
      <div :class="{'text-red-500': is_error}">
        <span v-if="is_error">Error:</span>
        {{ message }}<br/>
      </div>
    </div>

    <h2
      class="flex v-full justify-center text-l border border-ui-300 border-solid mb-5"
    >
      MFA Status: <span class="ml-1">{{ mfa_status }}</span>
    </h2>
    <div
      v-if="mfa_status==='ready'"
      class="flex flex-row v-full justify-center"
    >
      <div
        class="flex flex-col w-1/3 bg-ui-200 border border-ui-300 border-solid rounded-lg p-6 transition drop-shadow-md"
      >
        <div class="form-input">
          <label for="password" class="form-label">Password</label>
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
          <div v-if="passwordError" class="text-red-500">
            {{ passwordError }}
          </div>
        </div>
        <div class="col-span flex flex-row-reverse">
          <BusyButton
            extra_classes="btn-primary text-red-500"
            :busy="busy"
            :disabled="removeMfaFormDisabled"
            @click.stop="removeMfa"
          >
            Remove MFA
          </BusyButton>
        </div>
      </div>
    </div>
    <div v-if="mfa_status==='Not Enabled' || mfa_status==='init'"
         class="flex flex-row v-full justify-center"
    >
      <div
        class="flex flex-col w-1/3 bg-ui-200 border border-ui-300 border-solid rounded-lg p-6 transition drop-shadow-md"
      >
        <div v-if="!secret" class="form-input">
          <label for="password" class="form-label">Password</label>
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
          <div v-if="passwordError" class="text-red-500">
            {{ passwordError }}
          </div>
        </div>
        <div v-if="secret" class="flex">
          <img :src="qr_code" class="w-64 h-64 mb-5"/>
        </div>
        <div v-if="secret" class="flex mb-5">
          <span>Secret: </span> <span class="ml-5">{{ secret }}</span>
        </div>
        <div v-if="secret" class="form-input mb-5">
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
            autocomplete="off"
            @keydown.enter.prevent="focusNextInput($event)"
          />
        </div>

        <div class="col-span flex flex-row-reverse">
          <BusyButton
            v-if="!secret"
            extra_classes="btn-primary"
            :busy="busy"
            :disabled="initMfaFormDisabled"
            @click.stop="initMfa"
          >
            Start MFA Setup
          </BusyButton>
          <BusyButton
            v-if="secret"
            extra_classes="btn-primary"
            :busy="busy"
            :disabled="verifyMfaFormDisabled"
            @click.stop="verifyMfa"
          >
            Verify
          </BusyButton>
        </div>
      </div> <!-- login grid rows -->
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
import { useAuthStore } from '@/stores/auth';
import { decode } from '@auth0/auth0-spa-js/src/jwt';
import { storeToRefs } from 'pinia';
import { computed, onMounted, ref } from 'vue';
import par0Service from '@/integration/par0Service';
import BusyButton from '@/components/BusyButton.vue';

const authStore = useAuthStore();
const {accessToken} = storeToRefs(authStore);

const isLocal: boolean = (import.meta.env.VITE_IS_LOCAL || '').toLowerCase().trim() === 'true';

const password = ref(isLocal ? 'W00tWOOT!' : '');
const secret = ref('');
const qr_code = ref('');
const mfa_code = ref('');
const mfa_status = ref('');
const is_error = ref(false);
const message = ref('');
const busy = ref(false);
const app_name: string = (decode(accessToken.value).claims.aud || ['PAR0'])[0] || '';
console.log({app_name});
par0Service.setAppName(app_name);

const passwordError = computed(() => validatePassword(password.value));

onMounted(async () => {
  // document.querySelector<HTMLInputElement>('#password')?.focus();

  const urlParams = new URLSearchParams(window.location.search);
  is_error.value = (urlParams.get('error') || '0') === '1';


  mfa_status.value = (await par0Service.mfaStatus()).data?.mfa_status || 'error';


  if (mfa_status.value === 'init') {
    secret.value = (await par0Service.mfaSecret()).data?.mfa_secret || '';
    if (secret.value) {
      par0Service.mfaQrCode()
        .then((r) => {
          console.log(r);
          if (!r || r instanceof Error) return;
          qr_code.value = URL.createObjectURL(r);
        })
        .catch((e) => {
          message.value = getApiErrorMessage(e);
          is_error.value = true;
          busy.value = false
        });
    }
  }
});

const evalPassword = () => {
  return password.value && password.value.length > 7;
};
const initMfaFormDisabled = computed(() => {
  return busy.value || !(evalPassword());
});
const verifyMfaFormDisabled = computed(() => {
  return busy.value || String(mfa_code.value).length != 6;
});
const removeMfaFormDisabled = computed(() => {
  return busy.value || !(evalPassword());
});


const initMfa = () => {
  busy.value = true;
  message.value = '';
  is_error.value = false;

  par0Service.mfaInit(password.value)
    .then((r => {
        console.log(r);
        message.value = r.message || '';
        is_error.value = false;
        busy.value = false;
        secret.value = r.data?.mfa_secret || '';
        if (secret.value) {
          par0Service.mfaQrCode()
            .then((r) => {
              console.log(r);
              if (!r || r instanceof Error) return;
              qr_code.value = URL.createObjectURL(r);
            })
            .catch((e) => {
              message.value = getApiErrorMessage(e);
              is_error.value = true;
              busy.value = false
            });
        }
      })
    )
    .catch((e) => {
      message.value = getApiErrorMessage(e);
      is_error.value = true;
      busy.value = false
    });
}

const verifyMfa = () => {
  busy.value = true;
  message.value = '';
  is_error.value = false;

  par0Service.mfaVerify(mfa_code.value)
    .then((r => {
        console.log(r);
        message.value = r.message || '';
        is_error.value = false;
        busy.value = false;
        mfa_code.value = '';
        secret.value = '';
        qr_code.value = '';
        mfa_status.value = 'ready';
      })
    )
    .catch((e) => {
      message.value = getApiErrorMessage(e);
      is_error.value = true;
      busy.value = false
    });
}

const removeMfa = () => {
  busy.value = true;
  message.value = '';
  is_error.value = false;

  par0Service.mfaRemove(password.value)
    .then((r => {
        console.log(r);
        message.value = r.message || '';
        is_error.value = false;
        busy.value = false;
        mfa_code.value = '';
        secret.value = '';
        qr_code.value = '';
        mfa_status.value = 'Not Enabled';
      })
    )
    .catch((e) => {
      message.value = getApiErrorMessage(e);
      is_error.value = true;
      busy.value = false
    });
}

</script>
