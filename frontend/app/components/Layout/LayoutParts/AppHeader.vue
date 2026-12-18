<template>
  <RecipeDialogSearch ref="domSearchDialog" />

  <!-- Phone: a floating glass capsule; content scrolls underneath it -->
  <header
    v-if="floating"
    class="app-capsule glass d-print-none"
  >
    <RouterLink
      :to="routerLink"
      class="app-capsule__brand"
      aria-label="Mealie home"
    >
      <AppLogoMark :size="40" />
      <span class="app-wordmark app-capsule__word">Mealie</span>
    </RouterLink>
    <v-spacer />
    <template v-if="menu">
      <button
        type="button"
        class="app-capsule__btn glass"
        :aria-label="$t('search.search')"
        @click="activateSearch"
      >
        <svg
          viewBox="0 0 24 24"
          width="19"
          height="19"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          aria-hidden="true"
        >
          <circle
            cx="11"
            cy="11"
            r="6.5"
          />
          <path d="m20 20-4-4" />
        </svg>
      </button>
      <v-btn
        v-if="!loggedIn"
        variant="text"
        rounded="pill"
        class="app-capsule__login"
        to="/login"
      >
        <v-icon start>
          {{ $globals.icons.user }}
        </v-icon>
        {{ $t("user.login") }}
      </v-btn>
    </template>
  </header>

  <v-app-bar
    v-else
    clipped-left
    flat
    app
    color="transparent"
    height="68"
    class="d-print-none app-header"
  >
    <slot />
    <RouterLink
      :to="routerLink"
      class="app-header__brand"
      aria-label="Mealie home"
    >
      <AppLogoMark :size="40" />
      <span class="app-wordmark">Mealie</span>
    </RouterLink>

    <v-spacer />

    <!-- Navigation Menu -->
    <template v-if="menu">
      <v-responsive
        v-if="!xs"
        max-width="260"
        class="mr-2"
        @click="activateSearch"
      >
        <v-text-field
          readonly
          hide-details
          rounded="xl"
          variant="outlined"
          density="compact"
          :prepend-inner-icon="$globals.icons.search"
          :placeholder="$t('search.search-hint')"
        />
      </v-responsive>
      <v-btn
        v-else
        icon
        @click="activateSearch"
      >
        <v-icon> {{ $globals.icons.search }}</v-icon>
      </v-btn>
      <v-btn
        v-if="loggedIn"
        :variant="smAndUp ? 'text' : undefined"
        :icon="xs"
        @click="logout()"
      >
        <v-icon :start="smAndUp">
          {{ $globals.icons.logout }}
        </v-icon>
        {{ smAndUp ? $t("user.logout") : "" }}
      </v-btn>
      <v-btn
        v-else
        variant="text"
        nuxt
        to="/login"
      >
        <v-icon start>
          {{ $globals.icons.user }}
        </v-icon>
        {{ $t("user.login") }}
      </v-btn>
    </template>
  </v-app-bar>
</template>

<script setup lang="ts">
import AppLogoMark from "./AppLogoMark.vue";
import { useLoggedInState } from "~/composables/use-logged-in-state";
import type RecipeDialogSearch from "~/components/Domain/Recipe/RecipeDialogSearch.vue";

defineProps({
  menu: {
    type: Boolean,
    default: true,
  },
  /** Render the phone's floating capsule instead of the full-width app bar. */
  floating: {
    type: Boolean,
    default: false,
  },
});
const auth = useMealieAuth();
const { loggedIn } = useLoggedInState();
const route = useRoute();
const groupSlug = computed(() => route.params.groupSlug as string || auth.user.value?.groupSlug || "");
const { xs, smAndUp } = useDisplay();

const routerLink = computed(() => groupSlug.value ? `/g/${groupSlug.value}` : "/");
const domSearchDialog = ref<InstanceType<typeof RecipeDialogSearch> | null>(null);

function activateSearch() {
  domSearchDialog.value?.open();
}

function handleKeyEvent(e: KeyboardEvent) {
  const activeTag = document.activeElement?.tagName;
  if (e.key === "/" && activeTag !== "INPUT" && activeTag !== "TEXTAREA") {
    e.preventDefault();
    activateSearch();
  }
}

onMounted(() => {
  document.addEventListener("keydown", handleKeyEvent);
});

onBeforeUnmount(() => {
  document.removeEventListener("keydown", handleKeyEvent);
});

async function logout() {
  try {
    await auth.signOut("/login?direct=1");
  }
  catch (e) {
    console.error(e);
  }
}
</script>

<style scoped>
.v-toolbar {
  z-index: 2010 !important;
}

.app-wordmark {
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 1.375rem;
  letter-spacing: -0.01em;
  line-height: 1;
}

/* Desktop: a full-width glass bar over the page */
.app-header {
  background: rgba(var(--v-theme-background), 0.72) !important;
  -webkit-backdrop-filter: var(--glass-blur);
  backdrop-filter: var(--glass-blur);
  border-bottom: 1px solid rgba(var(--v-border-color), 0.1) !important;
}

.app-header__brand {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: 12px;
  color: inherit;
  text-decoration: none;
}

.app-header__brand .app-wordmark {
  font-size: 1.6rem;
}

/* Quiet outlined search: soften the border on the paper header */
.app-header :deep(.v-field__outline) {
  --v-field-border-opacity: 0.16;
}

@media (prefers-reduced-transparency: reduce) {
  .app-header {
    background: rgb(var(--v-theme-background)) !important;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}

/* Phone capsule */
.app-capsule {
  position: fixed;
  z-index: 2010;
  top: calc(env(safe-area-inset-top) + 12px);
  left: 12px;
  right: 12px;
  height: 56px;
  max-width: 720px;
  margin: 0 auto;
  border-radius: 28px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 8px;
  transition: opacity 0.25s ease;
}

.app-capsule__brand {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  color: inherit;
  text-decoration: none;
}

.app-capsule__brand :deep(.app-logo-mark) {
  border-radius: 10px;
}

.app-capsule__btn {
  flex: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  cursor: pointer;
  box-shadow:
    inset 0 1px 0 var(--glass-highlight),
    inset 0 -1px 0 var(--glass-shade);
}

.app-capsule__btn:focus-visible,
.app-capsule__brand:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: 2px;
}

.app-capsule__login {
  color: inherit;
}
</style>
