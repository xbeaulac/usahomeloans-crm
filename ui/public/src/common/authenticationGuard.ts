import {useAuthStore} from '@/stores/auth';
import {storeToRefs} from 'pinia';
import type {NavigationGuardNext, RouteLocationNormalized} from 'vue-router';
import router from '@/router'
import {watch} from 'vue';

export const authenticationGuard = (
  to: RouteLocationNormalized,
  from: RouteLocationNormalized,
  next: NavigationGuardNext
): void => {
  console.log('guard', {to, from});
  const store = useAuthStore();
  const {isAuthenticated, isLoading} = storeToRefs(store);
  const {login} = store;

  const guardAction = () => {
    console.log('guard action', {to, from});
    if (isAuthenticated.value) {
      return next();
    }

    // Create Auth0 callback URL
    const callBackRoute = router.resolve({
      name: 'Auth0Callback',
    });
    const absoluteURL = new URL(callBackRoute.href, window.location.origin).href;

    login({
      onRedirect: async (url) => window.location.replace(url),
      authorizationParams: {
        redirect_uri: absoluteURL
      },
      // Store path app is trying to navigate to
      appState: {
        targetUrl: to.fullPath,
      },
    });
  };

  if (!isLoading.value) {
    return guardAction();
  }
  // Open a client connection to Auth0
  store.createClient();
  // Watch for loading to change
  watch(isLoading, (currentValue) => {
    if (!currentValue) {
      return guardAction();
    }
  });

};
