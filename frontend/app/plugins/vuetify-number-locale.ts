import { toRef } from "vue";
import { numericGroupSeparator } from "~/lib/locale/numeric-group-separator";

// Vuetify 4.1's VNumberInput reads `numericGroupSeparator` from the locale adapter,
// but vuetify-nuxt-module 0.19's i18n adapter doesn't supply it, so every number
// field threw on render and showed empty (ingredient amounts in the recipe editor).
export default defineNuxtPlugin((nuxtApp) => {
  nuxtApp.hook("vuetify:ready", (vuetify) => {
    const locale = vuetify.locale as unknown as Record<string, any>;
    if (!locale.numericGroupSeparator) {
      locale.numericGroupSeparator = toRef(() => numericGroupSeparator(String(locale.current?.value ?? "en-US")));
    }
  });
});
