<template>
  <Teleport to="body">
    <Transition name="glass-sheet-scrim">
      <div
        v-if="modelValue"
        class="glass-sheet-scrim"
        aria-hidden="true"
        @click="close"
      />
    </Transition>
    <Transition
      name="glass-sheet"
      @after-enter="focusSheet"
    >
      <div
        v-if="modelValue"
        ref="sheet"
        class="glass-sheet glass"
        :class="[themeClass, { 'glass-sheet--dragging': dragging }]"
        :style="sheetStyle"
        role="dialog"
        aria-modal="true"
        :aria-label="title"
        tabindex="-1"
        @keydown.esc.stop="close"
        @touchstart="onTouchStart"
        @touchmove="onTouchMove"
        @touchend="onTouchEnd"
        @touchcancel="onTouchEnd"
      >
        <div
          class="glass-sheet__grabber"
          aria-hidden="true"
        />
        <div class="glass-sheet__header">
          <h2 class="glass-sheet__title">
            {{ title }}
          </h2>
          <slot name="header-append" />
        </div>
        <div
          ref="body"
          class="glass-sheet__body"
        >
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
/**
 * A floating Liquid Glass bottom sheet for the phone: it rises above the dock,
 * and closes on a tap outside, a drag down, or Escape.
 */
defineProps<{ title: string }>();
const modelValue = defineModel<boolean>({ default: false });

// Teleported outside v-app, so carry the theme class ourselves.
const theme = useTheme();
const themeClass = computed(() => `v-theme--${theme.current.value.dark ? "dark" : "light"}`);

const sheet = ref<HTMLElement>();
const body = ref<HTMLElement>();
const dragY = ref(0);
const dragging = ref(false);
const keyboardInset = ref(0);
let startY = 0;
let startX = 0;
let tracking = false;
let returnFocus: HTMLElement | null = null;

const sheetStyle = computed(() => ({
  "transform": dragY.value ? `translateY(${dragY.value}px)` : undefined,
  "--glass-sheet-keyboard": `${keyboardInset.value}px`,
}));

function close() {
  modelValue.value = false;
}

function focusSheet() {
  if (!sheet.value?.contains(document.activeElement)) {
    sheet.value?.focus({ preventScroll: true });
  }
}

// Drag down to dismiss, starting anywhere as long as the content is scrolled to its top.
function onTouchStart(e: TouchEvent) {
  const touch = e.touches[0];
  if (!touch || (body.value && body.value.scrollTop > 0)) {
    tracking = false;
    return;
  }
  const target = e.target as HTMLElement | null;
  if (target?.closest("input, textarea, select, [contenteditable]")) {
    tracking = false;
    return;
  }
  tracking = true;
  startY = touch.clientY;
  startX = touch.clientX;
}

function onTouchMove(e: TouchEvent) {
  const touch = e.touches[0];
  if (!tracking || !touch) {
    return;
  }
  const dy = touch.clientY - startY;
  const dx = Math.abs(touch.clientX - startX);
  if (!dragging.value && (dy < 6 || dx > dy)) {
    if (dy < -6 || dx > 10) {
      tracking = false;
    }
    return;
  }
  dragging.value = true;
  dragY.value = Math.max(0, dy);
}

function onTouchEnd() {
  if (dragging.value && dragY.value > 90) {
    close();
  }
  tracking = false;
  dragging.value = false;
  dragY.value = 0;
}

// Keep the sheet above the on-screen keyboard.
function onViewportChange() {
  const vv = window.visualViewport;
  if (!vv) {
    return;
  }
  keyboardInset.value = Math.max(0, window.innerHeight - vv.height - vv.offsetTop);
}

watch(modelValue, (open) => {
  if (open) {
    returnFocus = document.activeElement as HTMLElement | null;
    window.visualViewport?.addEventListener("resize", onViewportChange);
    window.visualViewport?.addEventListener("scroll", onViewportChange);
  }
  else {
    window.visualViewport?.removeEventListener("resize", onViewportChange);
    window.visualViewport?.removeEventListener("scroll", onViewportChange);
    keyboardInset.value = 0;
    returnFocus?.focus?.({ preventScroll: true });
    returnFocus = null;
  }
});

function onDocumentKeydown(e: KeyboardEvent) {
  if (e.key === "Escape" && modelValue.value) {
    close();
  }
}

onMounted(() => document.addEventListener("keydown", onDocumentKeydown));
onBeforeUnmount(() => {
  document.removeEventListener("keydown", onDocumentKeydown);
  window.visualViewport?.removeEventListener("resize", onViewportChange);
  window.visualViewport?.removeEventListener("scroll", onViewportChange);
});
</script>

<style scoped>
.glass-sheet-scrim {
  position: fixed;
  inset: 0;
  z-index: 2005;
  background: rgba(10, 8, 6, 0.32);
  touch-action: none;
}

.glass-sheet {
  position: fixed;
  z-index: 2020;
  left: 10px;
  right: 10px;
  bottom: max(var(--app-dock-clearance, 16px), calc(var(--glass-sheet-keyboard, 0px) + 10px));
  max-height: calc(100dvh - var(--app-dock-clearance, 16px) - env(safe-area-inset-top) - 24px);
  margin: 0 auto;
  max-width: 560px;
  display: flex;
  flex-direction: column;
  border-radius: 34px;
  padding: 0 16px 18px;
  background: rgba(40, 33, 29, 0.6);
  outline: none;
  transition: transform 0.28s cubic-bezier(0.2, 0.9, 0.3, 1);
}

.glass-sheet.v-theme--light {
  background: rgba(253, 249, 243, 0.8);
}

.glass-sheet--dragging {
  transition: none;
}

.glass-sheet__grabber {
  flex: none;
  width: 40px;
  height: 5px;
  border-radius: 3px;
  margin: 8px auto 0;
  background: currentColor;
  opacity: 0.35;
}

.glass-sheet__header {
  flex: none;
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 10px 4px 12px;
}

.glass-sheet__title {
  flex: 1;
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.375rem;
  font-weight: 600;
  line-height: 1.2;
}

.glass-sheet__body {
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  margin: 0 -4px;
  padding: 0 4px;
}

.glass-sheet-enter-active,
.glass-sheet-leave-active {
  transition:
    transform 0.32s cubic-bezier(0.2, 0.9, 0.3, 1),
    opacity 0.2s ease;
}

.glass-sheet-enter-from,
.glass-sheet-leave-to {
  transform: translateY(calc(100% + 40px));
  opacity: 0;
}

.glass-sheet-scrim-enter-active,
.glass-sheet-scrim-leave-active {
  transition: opacity 0.25s ease;
}

.glass-sheet-scrim-enter-from,
.glass-sheet-scrim-leave-to {
  opacity: 0;
}

@media (prefers-reduced-transparency: reduce) {
  .glass-sheet {
    background: var(--glass-solid);
  }
}

@media (prefers-reduced-motion: reduce) {
  .glass-sheet-enter-active,
  .glass-sheet-leave-active {
    transition: opacity 0.15s ease;
  }
  .glass-sheet-enter-from,
  .glass-sheet-leave-to {
    transform: none;
  }
}
</style>
