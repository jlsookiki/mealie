<template>
  <section class="shelf">
    <header class="shelf__header">
      <div class="shelf__heading">
        <h2 class="shelf__title">
          {{ title }}
        </h2>
        <p
          v-if="subtitle"
          class="shelf__subtitle"
        >
          {{ subtitle }}
        </p>
      </div>
      <v-spacer />
      <v-btn
        v-if="to"
        :to="to"
        variant="text"
        size="small"
        color="primary"
        class="shelf__see-all"
      >
        See all
      </v-btn>
      <template v-if="$vuetify.display.mdAndUp && !loading">
        <v-btn
          icon
          variant="text"
          size="small"
          :disabled="atStart"
          aria-label="Scroll left"
          @click="scrollByPage(-1)"
        >
          <v-icon :icon="$globals.icons.chevronLeft" />
        </v-btn>
        <v-btn
          icon
          variant="text"
          size="small"
          :disabled="atEnd"
          aria-label="Scroll right"
          @click="scrollByPage(1)"
        >
          <v-icon :icon="$globals.icons.chevronRight" />
        </v-btn>
      </template>
    </header>

    <div
      ref="track"
      class="shelf__track"
      @scroll.passive="updateEdges"
    >
      <template v-if="loading">
        <div
          v-for="n in 4"
          :key="n"
          class="shelf__card shelf__card--skeleton"
        />
      </template>
      <NuxtLink
        v-for="recipe in recipes"
        v-else
        :key="recipe.id!"
        :to="`/g/${groupSlug}/r/${recipe.slug}`"
        class="shelf__card"
      >
        <RecipeCardImage
          small
          height="100%"
          class="shelf__image"
          :recipe-id="recipe.id!"
          :slug="recipe.slug"
          :name="recipe.name"
          :image-version="recipe.image ?? null"
        />
        <div class="shelf__scrim" />
        <span
          v-if="chipFor(recipe)"
          class="glass-chip shelf__chip"
        >{{ chipFor(recipe) }}</span>
        <div class="shelf__caption">
          <span class="shelf__name">{{ recipe.name }}</span>
        </div>
      </NuxtLink>
    </div>
  </section>
</template>

<script setup lang="ts">
import RecipeCardImage from "~/components/Domain/Recipe/RecipeCardImage.vue";
import type { Recipe } from "~/lib/api/types/recipe";

interface Props {
  title: string;
  subtitle?: string;
  recipes: Recipe[];
  groupSlug: string;
  loading?: boolean;
  /** "See all" destination; hidden when empty. */
  to?: string;
  /** Small label chip on the photo, e.g. "Made 3 days ago". */
  meta?: (recipe: Recipe) => string | null;
}
const props = withDefaults(defineProps<Props>(), {
  subtitle: "",
  loading: false,
  to: "",
  meta: undefined,
});

/** The row's own label (e.g. "Made 3 days ago"), else the recipe's first category. */
function chipFor(recipe: Recipe) {
  return props.meta?.(recipe) || recipe.recipeCategory?.[0]?.name || null;
}

const track = ref<HTMLElement>();
const atStart = ref(true);
const atEnd = ref(false);

function updateEdges() {
  const el = track.value;
  if (!el) {
    return;
  }
  atStart.value = el.scrollLeft <= 4;
  atEnd.value = el.scrollLeft + el.clientWidth >= el.scrollWidth - 4;
}

function scrollByPage(direction: 1 | -1) {
  const el = track.value;
  if (!el) {
    return;
  }
  el.scrollBy({ left: direction * el.clientWidth * 0.85, behavior: "smooth" });
}

watch(
  () => [props.recipes.length, props.loading],
  () => nextTick(updateEdges),
);
onMounted(updateEdges);
</script>

<style scoped>
.shelf {
  margin-bottom: 28px;
}

.shelf__header {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  padding: 0 16px 10px;
}

.shelf__title {
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-weight: 600;
  line-height: 1.2;
  margin: 0;
}

.shelf__subtitle {
  margin: 2px 0 0;
  font-size: 0.85rem;
  color: rgba(var(--v-theme-on-background), 0.6);
}

.shelf__see-all {
  margin-bottom: -4px;
}

.shelf__track {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scroll-snap-type: x mandatory;
  scroll-padding-inline: 16px;
  padding: 2px 16px 8px;
  scrollbar-width: none;
}

.shelf__track::-webkit-scrollbar {
  display: none;
}

.shelf__card {
  position: relative;
  flex: 0 0 auto;
  width: min(54vw, 220px);
  aspect-ratio: 4 / 5;
  border-radius: 24px;
  overflow: hidden;
  scroll-snap-align: start;
  box-shadow: var(--ms-shadow-sm);
  color: inherit;
  text-decoration: none;
  transform: translateZ(0);
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease;
}

.shelf__card:hover,
.shelf__card:focus-visible {
  transform: translateY(-3px);
  box-shadow: var(--ms-shadow-md);
  outline: none;
}

.shelf__card:focus-visible {
  box-shadow:
    0 0 0 3px rgba(var(--v-theme-primary), 0.5),
    var(--ms-shadow-md);
}

.shelf__card--skeleton {
  background: linear-gradient(
    100deg,
    rgba(var(--v-theme-on-background), 0.06) 30%,
    rgba(var(--v-theme-on-background), 0.11) 50%,
    rgba(var(--v-theme-on-background), 0.06) 70%
  );
  background-size: 200% 100%;
  animation: shelf-shimmer 1.4s ease-in-out infinite;
}

@keyframes shelf-shimmer {
  from {
    background-position: 150% 0;
  }
  to {
    background-position: -50% 0;
  }
}

.shelf__image {
  position: absolute;
  inset: 0;
}

.shelf__image :deep(.v-img) {
  height: 100%;
}

.shelf__card:hover .shelf__image :deep(.v-img__img) {
  transform: scale(1.04);
}

.shelf__image :deep(.v-img__img) {
  transition: transform 0.4s ease;
}

.shelf__scrim {
  position: absolute;
  inset: 45% 0 0;
  background: linear-gradient(to bottom, transparent, rgba(30, 22, 16, 0.78));
  pointer-events: none;
}

.shelf__caption {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 12px 14px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  color: #fff8ef;
  pointer-events: none;
}

.shelf__chip {
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 1;
  pointer-events: none;
}

.shelf__name {
  font-family: var(--font-display);
  font-size: 1.08rem;
  font-weight: 600;
  line-height: 1.22;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
  text-shadow: 0 1px 6px rgba(0, 0, 0, 0.25);
}

@media (min-width: 960px) {
  .shelf__header,
  .shelf__track {
    padding-left: 24px;
    padding-right: 24px;
  }
  .shelf__track {
    scroll-padding-inline: 24px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .shelf__card,
  .shelf__image :deep(.v-img__img) {
    transition: none;
  }
  .shelf__card--skeleton {
    animation: none;
  }
}
</style>
