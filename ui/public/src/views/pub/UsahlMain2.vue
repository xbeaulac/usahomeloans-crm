<template>

  <section class="usahl-main">
    <div>
      <h1>Talk to a <span>real</span> bank representative about your loan.</h1>
      <p class="text">
        At USA Home Loans, there's no middle-man. You will be in direct
        contact with one of our bank representatives.
        Whether it's a new mortgage, refinance, or reverse mortgage, USAHL has
        you covered.
      </p>
      <div class="button-container">
        <XButton
          type="primary"
          @click="showContactModal"
        >
          Contact Me
        </XButton>
        <XButton
          type="secondary"
        >
          Learn More
        </XButton>
      </div>
    </div>
  </section>
  <vue-final-modal
    v-if="contactMeModal"
    v-model="contactMeModal.show"
    classes="modal-container"
    :click-to-close="false"
    content-class="modal-content"
    esc-to-close
  >
    <section class="cta">
      <loader v-if="submitting" type="clock" class="big-loader"></loader>

      <XGrid
        rows="3"
        width="70%"
        gap="2rem"
        align="stretch"
      >
        <h3>Contact a bank representative today</h3>
        <XGrid
          columns="2fr 2fr"
          gap="0.4rem"
        >
          <XTextField
            v-model="firstName"
            type="text"
            label="First Name"
            :required="required"
          />
          <XTextField
            v-model="lastName"
            type="text"
            label="Last Name"
            :required="required"
          />
          <XTextField
            v-model="email"
            type="email"
            label="Email"
            placeholder="example@mail.com"
            :required="required"
          />
          <XTextField
            v-model="phone"
            type="tel"
            label="Phone Number"
            placeholder="1234567890"
            :required="required"
          />
          <XTextField
            v-model="addr1"
            type="text"
            label="Address 1"
            :required="required"
          />
          <XTextField
            v-model="addr2"
            type="text"
            label="Address 2 (optional)"
          />
          <XTextField
            v-model="city"
            type="text"
            label="City"
            :required="required"
          />
          <XSelect
            v-model="state"
            :options="localStateList"
            label="State"
            :required="required"
          />
          <XTextField
            v-model="zipcode"
            type="text"
            label="Zip Code"
            :required="required"
          />
        </XGrid>
        <XLabel :required="required">Required fields</XLabel>
      </XGrid>
      <XGrid
        columns="2fr 2fr"
        gap="0.4rem"
      >
        <XButton
          :disabled="contactMeFormDisabled"
          type="primary"
          @click.stop="onContactMe">
          Request Bank Representative Contact
        </XButton>
        <XButton
          :disabled="submitting"
          @click.stop="hideModal('contactMe2')">
          Cancel
        </XButton>
      </XGrid>
    </section>
  </vue-final-modal>
  <footer>
    <p class="text-sm">
      the amazing footer
    </p>
  </footer>
</template>

<script lang="ts" setup>
import { IModal, useModalStore } from '@/stores/modal';
import { computed, type Ref, ref } from 'vue';
import {
  statesList,
  statesDictList,
  validateEmail,
  validatePhone
} from '@/common/utils';
import XSelect from '@/components/gds/elements/XSelect.vue';
import XButton from '@/components/gds/elements/XButton.vue';
import XTextField from '@/components/gds/elements/XTextField.vue';
import type { ILead, LeadState } from '@/types/lead-types';
import leadService from '@/integration/leadService';
import XGrid from '@/components/gds/elements/XGrid.vue';
import XLabel from '@/components/gds/elements/XLabel.vue';
import {useToast} from 'vue-toastification';
import loader from '@/components/Loader.vue';

const toast = useToast();

const modalStore = useModalStore();
const {addModal, showModal, hideModal} = modalStore;
const contactMeModal: IModal = addModal('contactMe2');
const submitting = ref(false);
const firstName = ref('');
const lastName = ref('');
const email = ref('');
const phone = ref('');
const addr1 = ref('');
const addr2 = ref('');
const city = ref('');
const localStateList = statesList;
const state = ref('');
const zipcode = ref('');
const required = ref(true);

const evalEmail = () => validateEmail(email.value);
const evalPhone = () => validatePhone(phone.value);
const contactMeFormDisabled = computed(() =>
  !(firstName.value && lastName.value && city.value && state.value && zipcode.value && evalEmail() && evalPhone())
);

const showContactModal = () => {
  console.log('modal opening');
  showModal('contactMe2');
}

const onContactMe = async () => {
  const stateObj = statesDictList.find((obj) => {
    return obj.nm === state.value;
  });

  const lead: ILead = {
    // loanAmount: 100000,
    'firstName': firstName.value,
    'lastName': lastName.value,
    email: email.value,
    phone: phone.value,
    address: {
      'street1': addr1.value,
      'street2': addr2.value,
      'city': city.value,
      'state': stateObj!.abbrev,
      'zipcode': zipcode.value
    }
  } as ILead;
  submitting.value = true;
  try {
    await leadService.contactMe(lead);
    toast.success(`Thank you for providing your information.\nA bank representative will contact you within 24 hours.\nHave a great day!`, {
      timeout: 6000,
    });
  }catch(err: any) {
    toast.error('Failed to submit the request. Please try again.');
  }finally {
    submitting.value = false;
    hideModal('contactMe2');
  }
};

</script>

<style lang="scss" scoped>
section {
  margin-bottom: var(--s24);
}

h2 {
  margin-bottom: var(--s12);
}

h3 {
  margin-bottom: var(--s6);
}

.usahl-main {
  width: 100vw;
  height: 100vh;
  background: url("@/assets/hero.webp") no-repeat bottom;
  background-size: cover;

  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: center;

}
.big-loader {
  width: 50%;
  height: 50%;
  left: 25%;
  top: 25%;
}
h1 {
  font-size: 6.4rem;
  font-family: var(--sans-serif);
  letter-spacing: -0.1rem;
  line-height: 0.95;
  margin-bottom: var(--s6);

  span {
    font-family: var(--serif);
    font-style: italic;
  }
}

.text {
  width: 35vw;
  margin-bottom: var(--s8);
}

.button-container {
  display: flex;
  gap: var(--s4);
  margin-bottom: var(--s16);
}

form {
  display: grid;
  grid-template-columns: repeat(2, 25.6rem);
  gap: var(--s6);
}

.cta {
  background-color: #B9E8AA;
  padding: var(--s6);
  //border-radius: var(--radius);
  //margin: 0 var(--s16);
}

footer {
  margin-top: var(--s24);
}
</style>
