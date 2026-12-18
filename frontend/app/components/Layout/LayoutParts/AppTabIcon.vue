<template>
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    xmlns="http://www.w3.org/2000/svg"
    width="24"
    height="24"
    aria-hidden="true"
    class="app-tab-icon"
  >
    <template v-if="name === 'recipes'">
      <path d="M12 7c-.8-2.6 1.3-4.2 2.8-3.3 1.2.7.7 2.6-2.8 3.3z" :fill="active ? SAGE : 'none'" />
      <path
        d="M12 7c-2.8-1.8-6.2-1.8-8.5-.5A1 1 0 0 0 3 7.4v10.1a1 1 0 0 0 1.4.9c2.3-.9 5.3-.7 7.6 1.1 2.3-1.8 5.3-2 7.6-1.1a1 1 0 0 0 1.4-.9V7.4a1 1 0 0 0-.5-.9c-2.3-1.3-5.7-1.3-8.5.5z"
        v-bind="activeWash"
      />
      <path d="M12 7v12.5" />
    </template>

    <template v-else-if="name === 'finder'">
      <circle cx="10.5" cy="10.5" r="7" v-bind="activeWash" />
      <path d="m15.5 15.5 5 5" />
      <path d="M8 13.5 12 9.5a1.4 1.4 0 0 1 2 2L10 15.5c-.7.5-1.7.3-2-.5a1.2 1.2 0 0 1 0-1.5z" :fill="active ? SAFFRON : 'none'" />
      <path d="m13.2 8.8 1.6-1.6" />
    </template>

    <template v-else-if="name === 'mealplan'">
      <rect
        x="3.5"
        y="4.5"
        width="17"
        height="16"
        rx="3.5"
        v-bind="activeWash"
      />
      <path d="M7.5 2.5v3" />
      <path d="M16.5 2.5v3" />
      <path d="M3.5 9.5h17" />
      <path d="M8.5 14.5h7c0 2.5-1.5 4-3.5 4s-3.5-1.5-3.5-4z" :fill="active ? SAGE : 'none'" />
    </template>

    <template v-else-if="name === 'shopping'">
      <path d="M14 9.5l2.4-5.2a1.3 1.3 0 0 1 2.3 1.1L16.5 9.5" :fill="active ? SAFFRON : 'none'" />
      <path d="m15.5 6 1.5.8" />
      <path d="M5.5 9.5h13l-1.2 10a2 2 0 0 1-2 1.8H8.7a2 2 0 0 1-2-1.8L5.5 9.5z" v-bind="activeWash" />
      <path d="M9.5 9.5V7a2.5 2.5 0 0 1 5 0v2.5" />
    </template>

    <template v-else>
      <circle cx="12" cy="12" r="8.5" v-bind="activeWash" />
      <path d="M8.5 6.5C9.8 5.8 14.2 5.8 15.5 6.5" />
      <circle cx="7.5" cy="12.5" r="1.5" fill="currentColor" stroke="none" />
      <circle cx="12" cy="12.5" r="1.5" :fill="active ? SAGE : 'currentColor'" stroke="none" />
      <circle cx="16.5" cy="12.5" r="1.5" fill="currentColor" stroke="none" />
    </template>
  </svg>
</template>

<script setup lang="ts">
import type { TabIconName } from "~/types/application-types";

const props = withDefaults(defineProps<{
  name: TabIconName;
  active?: boolean;
}>(), {
  active: false,
});

const SAGE = "#8E9C74";
const SAFFRON = "#E0A64E";

// The active variant fills the main shape with a faint wash of the tab colour.
const activeWash = computed(() => (props.active ? { "fill": "currentColor", "fill-opacity": "0.22" } : {}));
</script>

<style scoped>
.app-tab-icon {
  display: block;
  flex: none;
}
</style>
