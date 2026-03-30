import {createRouter, createWebHistory} from 'vue-router';
import {authenticationGuard} from '@/common/authenticationGuard';
// import ComingSoon from '@/views/pub/ComingSoon.vue';
// import UsahlMain from '@/views/pub/UsahlMain.vue';
// import UsahlMain2 from '@/views/pub/UsahlMain2.vue';
import Auth0Callback from '@/views/leadm/Auth0Callback.vue';
// import Admin from '@/views/leadm/Admin.vue';
// import Home from '@/views/leadm/Home.vue';
// import LeadDetail from '@/views/leadm/LeadDetail.vue';
// import Leads from '@/views/leadm/Leads.vue';
// import Status from '@/views/leadm/Status.vue';
// import LeadMachineLayout from '@/views/leadm/LeadMachineLayout.vue';

const routes = [
  {
    path: '/',
    name: 'Usahl',
    // component: ComingSoon,
    component: () => import('@/views/pub/ComingSoon.vue'),
  },
  {
    path: '/stage',
    name: 'UsahlStage',
    // component: UsahlMain,
    component: () => import('@/views/pub/UsahlMain.vue'),
    beforeEnter: authenticationGuard,
  },
  {
    path: '/stage2',
    name: 'UsahlStage2',
    // component: UsahlMain2,
    component: () => import('@/views/pub/UsahlMain2.vue'),
    beforeEnter: authenticationGuard,
  },
  {
    path: '/leadm',
    name: 'LeadMachineLayout',
    component: () => import('@/views/leadm/LeadMachineLayout.vue'),
    beforeEnter: authenticationGuard,
    children: [
      {
        path: '',
        name: 'LMHome',
        component: () => import('@/views/leadm/Home.vue'),
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/leadm/Dashboard.vue')
      },
      {
        path: 'leads',
        name: 'Leads',
        component: () => import('@/views/leadm/Leads.vue'),
      },
      {
        path: 'lead/:id?',
        name: 'LeadDetail',
        component: () => import('@/views/leadm/LeadDetail.vue'),
        props: true,
      },
      {
        path: 'about',
        name: 'About', // route level code-splitting
        // this generates a separate chunk (About.[hash].js) for this route
        // which is lazy-loaded when the route is visited.
        component: () => import('@/views/leadm/About.vue'),
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/leadm/Settings.vue'),
      },
      {
        path: 'status',
        name: 'Status',
        component: () => import('@/views/leadm/Status.vue'),
      },
    ]
  },
  {
    path: '/auth0callback',
    name: 'Auth0Callback',
    component: Auth0Callback,
  },

  {
    path: '/admin',
    name: 'Admin',
    // component: Admin,
    component: () => import('@/views/leadm/Admin.vue'),
    beforeEnter: authenticationGuard,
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
