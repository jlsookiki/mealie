<template>
  <section
    v-if="lessons.length"
    class="lessons"
  >
    <h2 class="lessons__title">
      <v-icon
        :icon="$globals.icons.chefHat"
        size="20"
        color="primary"
        class="mr-2"
      />
      From last time
    </h2>
    <ul class="lessons__list">
      <li
        v-for="lesson in visibleLessons"
        :key="lesson.id"
        class="lessons__item"
      >
        <img
          v-if="lesson.image === 'has image'"
          :src="recipeTimelineEventSmallImage(lesson.recipeId, lesson.id)"
          alt=""
          class="lessons__thumb"
          loading="lazy"
        >
        <div class="lessons__text">
          <span class="lessons__when">{{ when(lesson) }}</span>
          <p class="lessons__message">
            {{ lesson.eventMessage }}
          </p>
        </div>
      </li>
    </ul>
    <v-btn
      v-if="lessons.length > collapsedCount"
      variant="text"
      size="small"
      color="primary"
      class="lessons__more"
      @click="expanded = !expanded"
    >
      {{ expanded ? "Show less" : `Show ${lessons.length - collapsedCount} more` }}
    </v-btn>
  </section>
</template>

<script setup lang="ts">
import { formatDistanceToNowStrict, isToday } from "date-fns";
import { useStaticRoutes, useUserApi } from "~/composables/api";
import type { RecipeTimelineEventOut } from "~/lib/api/types/recipe";

interface Props {
  slug: string;
  /** Bump to refetch, e.g. after a new "made it" entry. */
  refreshKey?: number;
}
const props = withDefaults(defineProps<Props>(), {
  refreshKey: 0,
});

const api = useUserApi();
const { recipeTimelineEventSmallImage } = useStaticRoutes();

const collapsedCount = 2;
const lessons = ref<RecipeTimelineEventOut[]>([]);
const expanded = ref(false);
const visibleLessons = computed(() => (expanded.value ? lessons.value : lessons.value.slice(0, collapsedCount)));

function when(event: RecipeTimelineEventOut) {
  if (!event.timestamp) {
    return "";
  }
  const date = new Date(event.timestamp);
  // "Made it" entries are stamped at 23:59:59 local, so today's can sit in the future.
  return isToday(date) || date > new Date() ? "Today" : formatDistanceToNowStrict(date, { addSuffix: true });
}

async function load() {
  if (!props.slug) {
    return;
  }
  const { data } = await api.recipes.getAllTimelineEvents(1, 15, {
    orderBy: "timestamp",
    orderDirection: "desc",
    queryFilter: `recipe.slug="${props.slug}" AND eventType IN ["comment"]`,
  });
  lessons.value = (data?.items || [])
    .filter(event => (event.eventMessage || "").trim().length > 0)
    .slice(0, 5);
}

watch(() => [props.slug, props.refreshKey], load, { immediate: true });
</script>

<style scoped>
.lessons {
  margin: 4px 0 16px;
  padding: 14px 16px 10px;
  border-radius: var(--ms-radius-lg);
  background: rgba(var(--v-theme-primary), 0.06);
  border: 1px solid rgba(var(--v-theme-primary), 0.14);
}

.lessons__title {
  display: flex;
  align-items: center;
  margin: 0 0 8px;
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 600;
}

.lessons__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.lessons__item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.lessons__thumb {
  flex: 0 0 auto;
  width: 52px;
  height: 52px;
  object-fit: cover;
  border-radius: 10px;
}

.lessons__text {
  min-width: 0;
}

.lessons__when {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: rgba(var(--v-theme-on-surface), 0.55);
}

.lessons__message {
  margin: 1px 0 0;
  white-space: pre-line;
  line-height: 1.45;
}

.lessons__more {
  margin: 4px 0 0 -8px;
}
</style>
