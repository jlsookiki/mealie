<template>
  <div class="app-dock d-print-none">
    <nav
      ref="bar"
      class="app-dock__bar glass"
      aria-label="Main"
    >
      <span
        class="app-dock__pill"
        :style="pillStyle"
        aria-hidden="true"
      />
      <NuxtLink
        v-for="link in links"
        :key="link.title"
        :to="link.to"
        class="app-dock__item"
        :class="{ 'app-dock__item--active': activeLink === link.to }"
        :aria-current="activeLink === link.to ? 'page' : undefined"
      >
        <AppTabIcon
          v-if="link.tabIcon"
          :name="link.tabIcon"
          :active="activeLink === link.to"
        />
        <v-icon
          v-else
          size="24"
          :icon="link.icon"
        />
        <span class="app-dock__label">{{ link.shortTitle || link.title }}</span>
      </NuxtLink>

      <button
        type="button"
        class="app-dock__item"
        :class="{ 'app-dock__item--active': moreOpen }"
        :aria-expanded="moreOpen"
        @click="$emit('more')"
      >
        <AppTabIcon
          name="more"
          :active="moreOpen"
        />
        <span class="app-dock__label">More</span>
      </button>
    </nav>

    <button
      v-if="showAdd"
      type="button"
      class="app-dock__add glass glass--tinted"
      :aria-label="$t('general.create')"
      @click="$emit('add')"
    >
      <svg
        viewBox="0 0 24 24"
        width="26"
        height="26"
        fill="none"
        stroke="currentColor"
        stroke-width="2.4"
        stroke-linecap="round"
        aria-hidden="true"
      >
        <path d="M12 5v14M5 12h14" />
      </svg>
    </button>
  </div>
</template>

<script setup lang="ts">
import AppTabIcon from "./AppTabIcon.vue";
import type { SidebarLinks } from "~/types/application-types";

const props = withDefaults(defineProps<{
  links: SidebarLinks;
  /** Show the round "+" beside the dock. */
  showAdd?: boolean;
  moreOpen?: boolean;
}>(), {
  showAdd: false,
  moreOpen: false,
});

defineEmits<{ more: []; add: [] }>();

const route = useRoute();
const bar = ref<HTMLElement | null>(null);

// The most specific link wins, so Finder (/g/x/recipes/finder) doesn't also light up Recipes (/g/x).
const activeLink = computed(() => {
  const path = route.path.replace(/\/$/, "");
  let best: string | undefined;
  for (const link of props.links) {
    const to = link.to?.replace(/\/$/, "");
    if (!to || !(path === to || path.startsWith(`${to}/`))) {
      continue;
    }
    if (!best || to.length > best.length) {
      best = to;
    }
  }
  return best && props.links.find(link => link.to?.replace(/\/$/, "") === best)?.to;
});

// One pill that slides to the active tab, rather than each tab lighting up on its own.
const { style: pillStyle } = useSlidingIndicator(bar, ".app-dock__item--active", () => [activeLink.value, props.moreOpen]);
</script>

<style scoped>
.app-dock {
  position: fixed;
  z-index: 2010;
  left: 12px;
  right: 12px;
  bottom: var(--app-dock-bottom);
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 560px;
  margin: 0 auto;
  pointer-events: none;
  transition: opacity 0.25s ease;
}

.app-dock > * {
  pointer-events: auto;
}

.app-dock__bar {
  position: relative;
  flex: 1;
  min-width: 0;
  height: 66px;
  border-radius: 33px;
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 3px;
}

.app-dock__pill {
  position: absolute;
  top: 0;
  left: 0;
  border-radius: 26px;
  background: rgba(240, 149, 107, 0.16);
  pointer-events: none;
  transition:
    transform 0.42s cubic-bezier(0.3, 1.25, 0.4, 1),
    width 0.42s cubic-bezier(0.3, 1.25, 0.4, 1),
    opacity 0.2s ease;
}

.v-theme--light .app-dock__pill {
  background: rgba(var(--v-theme-primary), 0.12);
}

.app-dock__item {
  position: relative;
  z-index: 1;
  flex: 1 1 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  height: 56px;
  padding: 0;
  border: none;
  border-radius: 26px;
  background: transparent;
  cursor: pointer;
  color: rgba(var(--v-theme-on-background), 0.72);
  text-decoration: none;
  transition:
    color 0.2s ease,
    transform 0.18s cubic-bezier(0.3, 1.4, 0.5, 1);
  -webkit-tap-highlight-color: transparent;
}

.app-dock__item:active {
  transform: scale(0.9);
}

.app-dock__item--active :deep(.app-tab-icon) {
  animation: app-tab-pop 0.38s cubic-bezier(0.3, 1.5, 0.5, 1);
}

@keyframes app-tab-pop {
  0% {
    transform: scale(0.82);
  }
  60% {
    transform: scale(1.12);
  }
  100% {
    transform: scale(1);
  }
}

@media (prefers-reduced-motion: reduce) {
  .app-dock__pill,
  .app-dock__item {
    transition: none;
  }
  .app-dock__item--active :deep(.app-tab-icon) {
    animation: none;
  }
}

.app-dock__item:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: -2px;
}

.app-dock__item--active {
  color: #f0956b;
}

.v-theme--light .app-dock__item--active {
  color: rgb(var(--v-theme-primary));
}

.app-dock__label {
  max-width: 100%;
  font-family: var(--font-body);
  font-size: 0.65625rem;
  font-weight: 600;
  letter-spacing: -0.005em;
  line-height: 1.2;
  text-align: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-dock__add {
  flex: none;
  width: 66px;
  height: 66px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  cursor: pointer;
  transition: transform 0.15s ease;
}

/* Narrow phones: a slightly smaller "+" leaves room for full labels */
@media (max-width: 389.98px) {
  .app-dock {
    gap: 8px;
  }
  .app-dock__add {
    width: 60px;
    height: 60px;
  }
}

.app-dock__add:active {
  transform: scale(0.94);
}

.app-dock__add:focus-visible {
  outline: 2px solid #fff8ef;
  outline-offset: 3px;
}
</style>
