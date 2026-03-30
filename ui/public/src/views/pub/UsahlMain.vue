<template>
  <section class="usahl-main">
    <vue-final-modal
      v-if="contactMeModal"
      v-model="contactMeModal.show"
      classes="modal-container"
      click-to-close
      content-class="modal-content"
      esc-to-close
    >
      <ContactMeModal />
    </vue-final-modal>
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

  <footer>
    <p class="text-sm">
      the amazing footer
    </p>
  </footer>
</template>

<script lang="ts" setup>

import {IModal, useModalStore} from '@/stores/modal';
import XButton from '@/components/gds/elements/XButton.vue';
import ContactMeModal from '@/views/pub/ContactMeModal.vue';

const modalStore = useModalStore();
const {addModal, showModal} = modalStore;
const contactMeModal: IModal = addModal('contactMe');

const showContactModal = () => {
  console.log('modal opening');
  showModal('contactMe');
}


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

::v-deep(.modal-container) {
  display: flex;
  align-items: center;
  justify-content: center;
}

::v-deep(.modal-content) {
  width: 50vw;
  border-radius: var(--radius);
}

footer {
  margin-top: var(--s24);
}
</style>
