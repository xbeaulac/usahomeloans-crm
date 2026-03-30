<template>
  <div class="new-lead">
    <div class="header">
      <h2>New Lead</h2>
      <XButton
        icon="close"
        @click.stop="hideModal('newLead')"
      />
    </div>
    <div class="steps">
      <p class="text-md">
        {{ stepText }}
      </p>
      <p class="text-sm">
        Step {{ step + 1 }} of 4
      </p>
    </div>
    <form @submit.prevent="handleSubmit(direction)">
      <XInput
        v-if="step === 0"
        v-model="fullName"
        :required="required"
        class="span-all"
        label="Full name"
      />
      <XInput
        v-if="step === 0"
        v-model="birthday"
        :required="required"
        class="span-all"
        label="Birthday"
        type="date"
      />
      <XInput
        v-if="step === 0"
        v-model="email"
        class="span-all"
        label="Email"
        type="email"
      />
      <XInput
        v-if="step === 0"
        v-model="phoneNumber"
        class="span-all"
        label="Phone Number"
        type="tel"
      />
      <!--      <XInput-->
      <!--        type="email"-->
      <!--        label="Email"-->
      <!--      />-->
      <XInput
        v-if="step === 1"
        :required="required"
        class="span-all"
        label="Street 1"
      />
      <XInput
        v-if="step === 1"
        class="span-all"
        label="Street 2"
      />
      <XInput
        v-if="step === 1"
        :required="required"
        class="span-4"
        label="Zip Code"
        type="number"
      />
      <XInput
        v-if="step === 1"
        :options="states"
        :required="required"
        class="span-2"
        label="State"
      />

      <XInput
        v-if="step === 2"
        :required="required"
        class="span-all"
        label="Loan Amount"
        type="number"
      />
      <XInput
        v-if="step === 2"
        :required="required"
        class="span-all"
        label="Retail Price"
        type="number"
      />
      <XInput
        v-if="step === 2"
        :required="required"
        class="span-all"
        label="Current Loan"
        type="number"
      />
      <XInput
        v-if="step === 2"
        class="span-all"
        label="Profit Estimation"
        type="number"
      />

      <XInput
        v-if="step === 3"
        :options="['User 1', 'User 2']"
        class="span-all"
        label="Assignees"
      />
      <XInput
        v-if="step === 3"
        :options="['Tag 1', 'Tag 2']"
        class="span-all"
        label="Tags"
      />
      <div class="button-container">
        <XButton
          type="primary"
          @click="direction = 'next'"
        >
          {{ nextText }}
        </XButton>
        <XButton
          type="secondary"
          @click="handleBack"
        >
          {{ backText }}
        </XButton>
      </div>
    </form>
  </div>
</template>

<script lang="ts" setup>
import XInput from '@/components/elements/XInput.vue';
import XButton from '@/components/gds/elements/XButton.vue';
import { useModalStore } from '@/stores/modal';
import { ref, type Ref, watch } from 'vue';

const modalStore = useModalStore();
const { hideModal } = modalStore;

const step = ref(0);
const nextText = ref('Add Info');
const backText = ref('Cancel');
const stepText = ref('Basic Information');

const fullName = ref('');
const email = ref('');
const phoneNumber = ref('');
const birthday = ref('');

const required = ref(true);

watch(step, () => {
  switch (step.value) {
    case 0:
      nextText.value = 'Add Info';
      backText.value = 'Cancel';
      stepText.value = 'Basic Information';
      break;
    case 1:
      nextText.value = 'Use Address';
      backText.value = 'Back';
      stepText.value = 'Address';
      break;
    case 2:
      nextText.value = 'Add Figures';
      backText.value = 'Back';
      stepText.value = 'Figures';
      break;
    case 3:
      nextText.value = 'Create Lead';
      backText.value = 'Back';
      stepText.value = 'Project';
      break;
  }
});

const direction: Ref<'next' | 'back'> = ref('next');

const states = ['Alaska', 'Alabama', 'Arkansas', 'American Samoa', 'Arizona', 'California', 'Colorado', 'Connecticut', 'District of Columbia', 'Delaware', 'Florida', 'Georgia', 'Guam', 'Hawaii', 'Iowa', 'Idaho', 'Illinois', 'Indiana', 'Kansas', 'Kentucky', 'Louisiana', 'Massachusetts', 'Maryland', 'Maine', 'Michigan', 'Minnesota', 'Missouri', 'Mississippi', 'Montana', 'North Carolina', 'North Dakota', 'Nebraska', 'New Hampshire', 'New Jersey', 'New Mexico', 'Nevada', 'New York', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Puerto Rico', 'Rhode Island', 'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Virginia', 'Virgin Islands', 'Vermont', 'Washington', 'Wisconsin', 'West Virginia', 'Wyoming'];

const handleSubmit = (direction: string) => {
  if (direction === 'next') {
    step.value++;
  } else if (direction === 'back') {
    step.value--;
    required.value = true;
  }
};

const handleBack = () => {
  required.value = false;
  direction.value = 'back';
};

</script>

<style lang="scss" scoped>
.new-lead {
  background-color: var(--ui-bg-primary);
  border-radius: var(--radius);
  padding: var(--s4);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--s4);
}

.button-container {
  grid-column: 1 / -1;
  margin-top: 2.2rem;
  display: flex;
  gap: var(--s4);
}

.steps {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: var(--border) var(--ui-border);
  padding-bottom: var(--s2);
  margin-bottom: var(--s8);
}

.assign-yourself {
  align-self: end;
}
</style>
