<template>
  <div
    class="editor border border-solid border-ui-300 rounded-lg transition"
  >
    <editor-content
      class="p-4"
      :editor="editor"
    />
    <div v-if="editor" class="flex items-center px-3 pb-3 gap-0.5">
      <slot :editor="editor" />
    </div>
  </div>
</template>

<script setup lang="ts">
import {useEditor, EditorContent} from '@tiptap/vue-3';
import StarterKit from '@tiptap/starter-kit';
import {computed, onBeforeUnmount, watch} from 'vue';

interface Props {
  modelValue: string;
  buttons?: ('bold' | 'italic' | '@')[];
}

const props = defineProps<Props>();
const emit = defineEmits(['update:modelValue']);

const value = computed({
  get() {
    return props.modelValue;
  },
  set(value) {
    emit('update:modelValue', value);
  }
});

const editor = useEditor({
  content: props.modelValue,
  onUpdate: () => {
    emit('update:modelValue', editor.value?.getHTML());
  },
  extensions: [
    StarterKit,
  ],
});

watch(value, () => {
  // HTML
  const isSame = editor.value?.getHTML() === value.value;

  // JSON
  // const isSame = JSON.stringify(this.editor.getJSON()) === JSON.stringify(value)

  if (isSame) {
    return;
  }

  editor.value?.commands.setContent(value.value, false);
});

onBeforeUnmount(() => {
  editor.value?.destroy();
});
</script>

<style lang="postcss">
.editor:has(.ProseMirror-focused) {
  @apply outline-0 border border-solid border-primary-500 shadow-focus shadow-primary-500;
}

.ProseMirror {
  @apply outline-0 text-ui-800;
}

.ProseMirror > * + * {
  @apply mt-[0.75em];
}

.ProseMirror ul,
.ProseMirror ol {
  @apply px-4;
}

.ProseMirror h1,
.ProseMirror h2,
.ProseMirror h3,
.ProseMirror h4,
.ProseMirror h5,
.ProseMirror h6 {
  @apply tracking-wide;
}

.ProseMirror code {
  @apply bg-ui-300 text-ui-800 rounded-sm;
}

.ProseMirror pre {
  @apply bg-[#0D0D0D] text-white font-mono py-3 px-4 rounded-lg;
}

.ProseMirror pre code {
  @apply text-inherit p-0 bg-none text-sm;
}

.ProseMirror img {
  @apply max-w-full h-auto;
}

.ProseMirror blockquote {
  @apply pl-4 border-l border-solid border-l-ui-300;
}

.ProseMirror hr {
  @apply border-none border-t border-solid border-t-ui-300 my-8;
}
</style>
