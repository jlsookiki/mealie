<template>
  <div class="recipe-sheet-host">
    <Transition name="recipe-sheet-scrim">
      <div
        v-if="isOpen"
        class="recipe-sheet-scrim"
        aria-hidden="true"
        @click="close"
      />
    </Transition>
    <Transition
      name="recipe-sheet"
      @after-leave="onAfterLeave"
    >
      <div
        v-if="isOpen && displayedRoute"
        ref="sheetEl"
        class="recipe-sheet"
        :class="{ 'recipe-sheet--dragging': dragging }"
        :style="sheetStyle"
        role="dialog"
        aria-modal="true"
        :aria-label="sheetLabel"
        @keydown.esc="onEscape"
      >
        <div
          ref="scroller"
          class="recipe-sheet__scroller"
          tabindex="-1"
          @touchstart="onTouchStart"
          @touchmove="onTouchMove"
          @touchend="onTouchEnd"
          @touchcancel="onTouchEnd"
        >
          <div
            class="recipe-sheet__grabber"
            aria-hidden="true"
          />
          <!-- The recipe route renders here, through the router, exactly as the full page does. -->
          <NuxtPage :route="displayedRoute" />
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import type { RouteLocationNormalizedLoaded } from "vue-router";
import { useRecipeSheet } from "~/composables/use-recipe-sheet";
import { RecipeSheetKey } from "~/composables/recipe-page/recipe-sheet-context";

const { sheet, isOpen, close: closeSheet } = useRecipeSheet();

// Hold on to the last route so the sheet keeps showing its recipe while it
// slides away, after the router has already moved back to the list.
const displayedRoute = shallowRef<RouteLocationNormalizedLoaded | null>(null);
watch(
  () => sheet.value?.route,
  (route) => {
    if (route) {
      displayedRoute.value = route;
    }
  },
  { immediate: true },
);

const sheetLabel = computed(() => String(displayedRoute.value?.meta?.title || "Recipe"));

const sheetEl = ref<HTMLElement>();
const scroller = ref<HTMLElement>();
const dragY = ref(0);
const dragging = ref(false);
const dismissing = ref(false);

const sheetStyle = computed(() => (dragY.value ? { transform: `translateY(${dragY.value}px)` } : {}));

function close() {
  if (!isOpen.value || dismissing.value) {
    return;
  }
  closeSheet();
}

/** Slide the sheet off from wherever a drag left it, then step back. */
function dismissFromDrag() {
  dismissing.value = true;
  dragging.value = false;
  dragY.value = window.innerHeight;
  setTimeout(() => {
    dismissing.value = false;
    closeSheet();
  }, 220);
}

function onEscape(e: KeyboardEvent) {
  // Leave Escape to any dialog opened from inside the recipe.
  if (document.querySelector(".v-overlay--active")) {
    return;
  }
  e.stopPropagation();
  close();
}

provide(RecipeSheetKey, { close });

function onAfterLeave() {
  dragY.value = 0;
  if (!isOpen.value) {
    displayedRoute.value = null;
  }
}

// Drag down to dismiss when the recipe is scrolled to the top.
let startY = 0;
let startX = 0;
let startTime = 0;
let tracking = false;

function onTouchStart(e: TouchEvent) {
  const touch = e.touches[0];
  tracking = !!touch && (scroller.value?.scrollTop ?? 0) <= 0 && !dismissing.value;
  if (tracking && touch) {
    startY = touch.clientY;
    startX = touch.clientX;
    startTime = performance.now();
  }
}

function onTouchMove(e: TouchEvent) {
  const touch = e.touches[0];
  if (!tracking || !touch) {
    return;
  }
  const dy = touch.clientY - startY;
  const dx = Math.abs(touch.clientX - startX);
  if (!dragging.value) {
    if (dy < -4 || dx > 12) {
      tracking = false;
      return;
    }
    if (dy < 8 || dx > dy) {
      return;
    }
    dragging.value = true;
  }
  e.preventDefault();
  dragY.value = Math.max(0, dy);
}

function onTouchEnd() {
  if (!dragging.value) {
    tracking = false;
    return;
  }
  const elapsed = Math.max(1, performance.now() - startTime);
  const fast = dragY.value / elapsed > 0.6 && dragY.value > 40;
  tracking = false;
  if (dragY.value > 140 || fast) {
    dismissFromDrag();
    return;
  }
  dragging.value = false;
  dragY.value = 0;
}

// The page underneath keeps its scroll position; stop it scrolling while covered.
// Scroll anchoring stays off until the page has scaled back, or the browser reads
// the shrink-and-return as content moving and nudges the scroll position.
let anchorTimer: ReturnType<typeof setTimeout> | undefined;
watch(
  isOpen,
  (open) => {
    const root = document.documentElement;
    root.classList.toggle("recipe-sheet-open", open);
    clearTimeout(anchorTimer);
    if (open) {
      root.classList.add("recipe-sheet-settling");
      nextTick(() => scroller.value?.focus({ preventScroll: true }));
    }
    else {
      anchorTimer = setTimeout(() => root.classList.remove("recipe-sheet-settling"), 700);
    }
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  clearTimeout(anchorTimer);
  document.documentElement.classList.remove("recipe-sheet-open", "recipe-sheet-settling");
});
</script>

<style>
html.recipe-sheet-open {
  overflow: hidden;
}

html.recipe-sheet-settling {
  overflow-anchor: none;
}
</style>

<style scoped>
.recipe-sheet-scrim {
  position: fixed;
  inset: 0;
  z-index: 2040;
  background: rgba(10, 8, 6, 0.25);
}

.recipe-sheet {
  position: fixed;
  z-index: 2050;
  left: 0;
  right: 0;
  top: calc(env(safe-area-inset-top) + 14px);
  bottom: 0;
  overflow: hidden;
  border-radius: 34px 34px 0 0;
  background: rgb(var(--v-theme-surface));
  box-shadow: 0 -10px 40px rgba(0, 0, 0, 0.5);
  transition: transform 0.22s cubic-bezier(0.2, 0.9, 0.3, 1);
}

.recipe-sheet--dragging {
  transition: none;
}

.recipe-sheet__scroller {
  position: relative;
  height: 100%;
  overflow-y: auto;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  padding-bottom: calc(env(safe-area-inset-bottom) + 24px);
  outline: none;
}

.recipe-sheet__grabber {
  position: absolute;
  top: 8px;
  left: 50%;
  z-index: 5;
  width: 40px;
  height: 5px;
  margin-left: -20px;
  border-radius: 3px;
  background: rgba(239, 230, 220, 0.55);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.25);
  pointer-events: none;
}

/* Sticky bars inside the recipe stick to the sheet's top, not under an app bar. */
.recipe-sheet__scroller :deep(.editor-bar--top) {
  top: 0;
}

.recipe-sheet__scroller :deep(.fixed-bar) {
  top: 8px;
}

.recipe-sheet-enter-active {
  transition: transform 0.38s cubic-bezier(0.2, 0.9, 0.3, 1);
}

.recipe-sheet-leave-active {
  transition: transform 0.28s cubic-bezier(0.4, 0, 1, 1);
}

.recipe-sheet-enter-from,
.recipe-sheet-leave-to {
  transform: translateY(100%);
}

.recipe-sheet-scrim-enter-active,
.recipe-sheet-scrim-leave-active {
  transition: opacity 0.3s ease;
}

.recipe-sheet-scrim-enter-from,
.recipe-sheet-scrim-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .recipe-sheet-enter-active,
  .recipe-sheet-leave-active {
    transition: opacity 0.15s ease;
  }
  .recipe-sheet-enter-from,
  .recipe-sheet-leave-to {
    transform: none;
    opacity: 0;
  }
}
</style>
