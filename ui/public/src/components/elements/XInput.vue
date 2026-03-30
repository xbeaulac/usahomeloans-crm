<template>
  <div class="input-container">
    <div class="input-text-container">
      <label v-if="label">{{ label }}<span v-if="required"> *</span></label>
      <p
        v-if="desc"
        class="input-desc"
      >
        {{ desc }}
      </p>
    </div>
    <select
      v-if="mode === 'select' || options"
      :required="required"
    >
      <option
        disabled
        selected
        value=""
      />
      <option
        v-for="option in options"
        :key="option"
        :value="option"
        class="text"
      >
        {{ option }}
      </option>
    </select>
    <div
      v-else-if="mode === 'textarea'"
      class="textarea"
    >
      <textarea
        :placeholder="placeholder"
        :required="required"
        :value="modelValue"
        class="text textarea"
        @input="$emit('update:modelValue', $event.target.value)"
      />
    </div>
    <!--    <div-->
    <!--      v-else-if="mode === 'editor' && editor"-->
    <!--      class="editor"-->
    <!--    >-->
    <!--      <div class="toolbar">-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('bold') }"-->
    <!--          @click="editor.chain().focus().toggleBold().run()"-->
    <!--        >-->
    <!--          bold-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('italic') }"-->
    <!--          @click="editor.chain().focus().toggleItalic().run()"-->
    <!--        >-->
    <!--          italic-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('strike') }"-->
    <!--          @click="editor.chain().focus().toggleStrike().run()"-->
    <!--        >-->
    <!--          strike-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('code') }"-->
    <!--          @click="editor.chain().focus().toggleCode().run()"-->
    <!--        >-->
    <!--          code-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().unsetAllMarks().run()">-->
    <!--          clear marks-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().clearNodes().run()">-->
    <!--          clear nodes-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('paragraph') }"-->
    <!--          @click="editor.chain().focus().setParagraph().run()"-->
    <!--        >-->
    <!--          paragraph-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 1 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 1 }).run()"-->
    <!--        >-->
    <!--          h1-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 2 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 2 }).run()"-->
    <!--        >-->
    <!--          h2-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 3 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 3 }).run()"-->
    <!--        >-->
    <!--          h3-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 4 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 4 }).run()"-->
    <!--        >-->
    <!--          h4-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 5 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 5 }).run()"-->
    <!--        >-->
    <!--          h5-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('heading', { level: 6 }) }"-->
    <!--          @click="editor.chain().focus().toggleHeading({ level: 6 }).run()"-->
    <!--        >-->
    <!--          h6-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('bulletList') }"-->
    <!--          @click="editor.chain().focus().toggleBulletList().run()"-->
    <!--        >-->
    <!--          bullet list-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('orderedList') }"-->
    <!--          @click="editor.chain().focus().toggleOrderedList().run()"-->
    <!--        >-->
    <!--          ordered list-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('codeBlock') }"-->
    <!--          @click="editor.chain().focus().toggleCodeBlock().run()"-->
    <!--        >-->
    <!--          code block-->
    <!--        </button>-->
    <!--        <button-->
    <!--          :class="{ 'is-active': editor.isActive('blockquote') }"-->
    <!--          @click="editor.chain().focus().toggleBlockquote().run()"-->
    <!--        >-->
    <!--          blockquote-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().setHorizontalRule().run()">-->
    <!--          horizontal rule-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().setHardBreak().run()">-->
    <!--          hard break-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().undo().run()">-->
    <!--          undo-->
    <!--        </button>-->
    <!--        <button @click="editor.chain().focus().redo().run()">-->
    <!--          redo-->
    <!--        </button>-->
    <!--      </div>-->
    <!--      <editor-content :editor="editor" />-->
    <!--    </div>-->
    <input
      v-else
      :max="max"
      :min="min"
      :placeholder="placeholder"
      :required="required"
      :step="step"
      :type="type"
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
    >
  </div>
</template>

<script lang="ts" setup>
import {ref, ShallowRef} from 'vue';
// import {Editor, EditorContent, useEditor} from '@tiptap/vue-3'
// import StarterKit from '@tiptap/starter-kit'

type HTMLInputTypes =
  'button'
  | 'checkbox'
  | 'color'
  | 'date'
  | 'datetime-local'
  | 'email'
  | 'file'
  | 'hidden'
  | 'image'
  | 'month'
  | 'number'
  | 'password'
  | 'radio'
  | 'range'
  | 'reset'
  | 'search'
  | 'submit'
  | 'tel'
  | 'text'
  | 'time'
  | 'url'
  | 'week'


/* eslint-disable vue/require-default-prop */
interface Props {
  type?: HTMLInputTypes,
  label?: string,
  desc?: string,
  placeholder?: string,
  required?: boolean,
  mode?: 'input' | 'select' | 'textarea' | 'editor',
  options?: string[],
  min?: number,
  max?: number,
  step?: number,
  modelValue?: string | number, //used for v-model to work correctly
}

const props = withDefaults(defineProps<Props>(), {
  type: 'text',
  required: false,
  mode: 'input'
});

defineEmits(['update:modelValue']);

const labelGap = ref(props.label ? '0.8rem' : 0);
const textIndent = ref(props.type === 'date' ? '0.6rem' : '1.2rem');
const textTransform = ref(props.type === 'date' ? 'uppercase' : 'inherit');
// let editor: ShallowRef<Editor | undefined>;
// if (props.mode === 'editor') {
//   editor = useEditor({
//     content: '<p>I’m running Tiptap with Vue.js. 🎉</p>',
//     injectCSS: true,
//     onUpdate: ({editor}) => {
//       // console.log("Updated", editor.getText(), editor.getHTML());
//       // emit("update:modelValue", editor.getText().length ? editor.getHTML() : "");
//     },
//     extensions: [
//       StarterKit
//     ]
//   });
// }
// onMounted(() => {
//
// });

// onBeforeUnmount(()=> {
//   editor.value?.destroy()
// });


</script>

<style scoped lang="scss">
// INPUTS & FORMS
.input-container {
  width: auto;
  display: flex;
  flex-direction: column;
  gap: v-bind(labelGap);
}

.input-text-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

label, .input-desc {
  letter-spacing: 0.01em;
  line-height: 100%;
  font-size: 1.4rem;
}

label {
  font-weight: 500;
  text-transform: capitalize;

  span {
    color: red;
  }
}

.input-desc {
  color: var(--ui-content2);
}

input, select {
  background-color: var(--ui-bg-primary);
  height: var(--s10);
  border-radius: var(--radius);
  font-family: var(--sans-serif);
  font-size: 1.4rem;
  line-height: 1;
  font-weight: 400;
  text-indent: v-bind(textIndent);
  text-transform: v-bind(textTransform);
  padding-right: var(--s3);
  outline: none;
  border: var(--border) var(--ui-border);
  transition: all 0.18s;
}

select {
  appearance: none;
  -webkit-appearance: none;
  -moz-appearance: none;
  background: var(--ui-bg-primary) url("data:image/svg+xml;utf8,<svg fill='black' height='24' viewBox='0 0 24 24' width='24' xmlns='http://www.w3.org/2000/svg'><path d='M7 10l5 5 5-5z'/><path d='M0 0h24v24H0z' fill='none'/></svg>") no-repeat calc(100% - 0.4rem) 50%;
}

//select:hover,
//input:hover {
//  border: g.$border g.$color-ui-grey04;
//  box-shadow: 0 0 0 0.2rem g.$color-ui-grey04;
//}

input:focus-visible {
  border: var(--border) var(--ui-border);
  box-shadow: var(--shadow3);
}

.editor {
  margin-bottom: var(--s16);
  background-color: transparent;

  .toolbar {
    margin: 0;
    background: transparent;
    font-size: 1.2rem;


    button,
    input,
    select {
      font-size: inherit;
      font-family: inherit;
      color: black;
      margin: 0.1rem;
      border: 1px solid black;
      border-radius: 0.3rem;
      padding: 0.1rem 0.4rem;
      background: white;
      accent-color: black;

      &[disabled] {
        opacity: 0.3;
      }
    }

    .is-active {
      background: black;
      color: white;
    }
  }
}

.textarea {
  width: 100%;
}

.ProseMirror:focus {
  outline: none;
}

.ProseMirror {
  background-color: var(--ui-bg-primary);
  min-height: 100px;
  max-height: 400px;
  overflow-y: auto;
  font-size: 1.6rem;
  padding: 5px;
  line-height: 160%;
  border-radius: 0.6rem;
  box-shadow: 0 0.4rem 0.4rem hsl(155deg 10% 88%);
}
</style>
