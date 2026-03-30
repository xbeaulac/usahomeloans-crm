import { setupStore } from '@/stores/store';
import { createApp } from 'vue';
import VueSmoothScroll from 'vue3-smooth-scroll';

import type { PluginOptions } from 'vue-toastification';
import Toast from 'vue-toastification';
import 'vue-toastification/dist/index.css';

import { vfmPlugin } from 'vue-final-modal';


import "@/assets/gds2/style.scss";


import App from './App.vue';

export const app = createApp(App);
setupStore(app)


import router from './router';

app.use(vfmPlugin());
app.use(VueSmoothScroll);

const toastOptions: PluginOptions = {};
app.use(Toast, toastOptions);
app.use(router);

app.mount('#app');

