import Auth0Callback from '@/views/leadm/Auth0Callback.vue';
import {createRouter, createWebHistory} from 'vue-router';
import {authenticationGuard} from '@/common/authenticationGuard';

const routes = [
  {
    path: '/',
    name: 'PAR0',
    // component: ComingSoon,
    component: () => import('@/views/pub/ComingSoon.vue'),
    beforeEnter: authenticationGuard,
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/pub/Login.vue'),
  },
  {
    path: '/change_pw',
    name: 'change_pw',
    component: () => import('@/views/pub/ChangePw.vue'),
    // beforeEnter: authenticationGuard,
  },
  {
    path: '/manage_mfa',
    name: 'manage_mfa',
    component: () => import('@/views/ManageMfa.vue'),
    beforeEnter: authenticationGuard,
  },
  {
    path: '/auth0callback',
    name: 'Auth0Callback',
    component: Auth0Callback,
  },
  {
    path: '/404',
    name: 'PageNotFound',
    component: () => import('@/views/404.vue'),
  },
  {
    path: '/:catchAll(.*)', // Unrecognized path automatically matches 404
    redirect: '/404',
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

// For every new route scroll to the top of the page
// router.beforeEach(function (to, from, next) {
//   window.scrollTo(0, 0);
//   next();
// });

export default router;
