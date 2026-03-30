<template>
  <section>
    <div class="header">
      <XButton
        icon="close"
        icon-size="3.2rem"
        @click.stop="modalStore.hideModal('taskDetail'+taskNum)"
      />
      <h3>
        <span class="task-num">{{ taskNum }}</span> Task Detail
      </h3>
    </div>
    <ol class="text">
      <li>
        Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod
        tempor incididunt ut labore et
        dolore magna aliqua.
      </li>
      <li>Nec ullamcorper sit amet risus nullam eget.</li>
      <li>
        In hac habitasse platea dictumst vestibulum rhoncus est pellentesque
        elit.
      </li>
      <li>Adipiscing elit ut aliquam purus sit amet luctus venenatis.</li>
    </ol>
    <div class="button-container">
      <XButton
        icon="check"
        icon-size="2rem"
        mode="primary"
        text="Complete"
      />
      <XButton
        class="icon-edit"
        icon="edit"
        icon-size="2rem"
        text="Edit Task"
      />
      <XButton
        icon="delete"
        icon-size="2rem"
        mode="tertiary"
        text="Remove"
      />
    </div>
  </section>
</template>

<script lang="ts" setup>
import XButton from '@/components/elements/XButton.vue';
import {useModalStore} from '@/stores/modal';

const modalStore = useModalStore();


const props = defineProps({
  taskNum: {type: Number, required: true}
});
</script>

<style lang="scss" scoped>

section {
  background-color: var(--ui-bg-primary);
  border-radius: 1rem;
  padding: var(--s4);

  ol {
    //@include g.list(g.$s4)
  }

  .text-lg {
    margin-bottom: var(--s4);
  }

  .icon-delete:hover {
    color: var(--red-base);
  }

  .button-container {
    margin-top: var(--s12);
    display: grid;
    align-items: center;
    grid-template-columns: auto auto 1fr;
    gap: var(--s);

    .icon-delete {
      justify-self: end;
    }
  }
}
</style>
