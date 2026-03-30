<template>
  <div class="new-lead">
    <div class="header">
      <h2 v-if="!emailSubmitted">Let's talk about your loan</h2>
      <h2 v-else>Thank You!</h2>
      <XButton
        icon="close"
        @click.stop="hideModal('contactMe')"
      />
    </div>
    <section v-if="!emailSubmitted">
      <p>
        We value your privacy. Your email address is stored securely.
      </p>
      <XGrid
        p-t="s4"
        rows="1"
        width="90%"
        gap="2rem"
        align="stretch"
      >
        <XInput
          v-model="email"
          class="span-all"
          label="Email"
          type="email"
        />
        <XButton :disabled="contactMeFormDisabled" @click.stop="onContactMe">
          Send
        </XButton>
      </XGrid>
    </section>
    <section v-else>
      <p>
        {{ contact_me_response }}
      </p>
    </section>
  </div>
</template>

<script lang="ts" setup>
import XInput from '@/components/elements/XInput.vue';
import XButton from '@/components/gds/elements/XButton.vue';
import XGrid from '@/components/gds/elements/XGrid.vue';
import XLabel from '@/components/gds/elements/XLabel.vue';
import {useModalStore} from '@/stores/modal';
import {computed, ref, type Ref, watch} from 'vue';
import {validateEmail} from '@/common/utils';
import {ILead} from '@/types/lead-types';
import leadService from '@/integration/leadService';
import {AxiosError} from 'axios';

const modalStore = useModalStore();
const {hideModal} = modalStore;

const email = ref('');
const required = ref(true);
const emailSubmitted = ref(false);
const contact_me_response = ref('Congratulations! We\'re almost there. For your privacy and protection we\n' +
  '        need to verify your email address. We have sent you an email.\n' +
  '        Please open your email and click the verification link we have sent you.')

const evalEmail = () => {
  return validateEmail(email.value);
}


const contactMeFormDisabled = computed(() => {
  if (evalEmail()) {
    return false;
  }
  return true;
});


const onContactMe = async () => {
  try {
    const resp = await leadService.contactMeEmail(email.value);
    console.log('Please contact me');
  } catch (ae: any) {
    console.log('we have caught an exception');
    if (ae instanceof AxiosError) {
      console.log(
        'AxiosError:',
        (ae.response?.data as any)?.message || ae.message || 'AxiosError'
      );
      if (ae.response?.status === 409) {
        contact_me_response.value = 'Your email has already be registered with our system';
      }
    }
  } finally {
    emailSubmitted.value = true;
  }
};

</script>

<style lang="scss" scoped>
.new-lead {
  background-color: var(--ui-bg-secondary);
  border-radius: var(--radius);
  padding: var(--s4);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--s4);
}
</style>
