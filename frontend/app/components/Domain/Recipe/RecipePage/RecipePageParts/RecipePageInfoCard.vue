<template>
  <!-- Phone: the photo leads, with glass controls over it and the details as pills below -->
  <div v-if="compact">
    <RecipeDialogShare
      v-if="isOwnGroup && shareMounted"
      v-model="shareOpen"
      :recipe-id="recipe.id"
      :name="recipe.name"
    />
    <div class="recipe-hero">
      <RecipePageInfoCardImage
        :recipe="recipe"
        bleed
        @image-updated="$emit('image-updated', $event)"
      />
      <div class="recipe-hero__controls d-print-none">
        <button
          v-if="canGoBack"
          type="button"
          class="glass-round"
          :aria-label="$t('general.back')"
          @click="goBack"
        >
          <svg
            viewBox="0 0 24 24"
            width="22"
            height="22"
            fill="none"
            stroke="currentColor"
            stroke-width="2.2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="m14.5 5.5-6.5 6.5 6.5 6.5" />
          </svg>
        </button>
        <button
          type="button"
          class="glass-round recipe-hero__share"
          :aria-label="$t('general.share')"
          @click="share"
        >
          <svg
            viewBox="0 0 24 24"
            width="20"
            height="20"
            fill="none"
            stroke="currentColor"
            stroke-width="2.2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M12 15V3.5" />
            <path d="m7.5 8 4.5-4.5L16.5 8" />
            <path d="M5 13v5.5A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V13" />
          </svg>
        </button>
      </div>
      <RecipeLastMade
        v-if="isOwnGroup && recipe.image"
        :recipe="recipe"
        :can-set-cover="canEdit"
        variant="hero"
        class="recipe-hero__made d-print-none"
        @image-updated="$emit('image-updated', $event)"
        @event-created="$emit('made-it')"
        @last-made="lastMade = $event"
      />
    </div>

    <div class="recipe-intro">
      <h1 class="recipe-intro__title">
        {{ recipe.name }}
      </h1>
      <div
        v-if="metaPills.length"
        class="recipe-intro__meta"
      >
        <span
          v-for="pill in metaPills"
          :key="pill.key"
          class="recipe-pill"
          :class="{ 'recipe-pill--quiet': pill.quiet }"
        >{{ pill.text }}</span>
      </div>
      <RecipeRating
        v-if="showRating"
        :key="recipe.slug"
        :model-value="recipe.rating"
        :recipe-id="recipe.id"
        :slug="recipe.slug"
        class="recipe-intro__rating"
      />
      <!-- No photo yet: the cover offers its own camera actions, so this sits below -->
      <RecipeLastMade
        v-if="isOwnGroup && !recipe.image"
        :recipe="recipe"
        :can-set-cover="canEdit"
        class="recipe-intro__made"
        @image-updated="$emit('image-updated', $event)"
        @event-created="$emit('made-it')"
      />
      <SafeMarkdown
        v-if="recipe.description"
        :source="recipe.description"
        class="recipe-intro__desc"
      />
    </div>
  </div>

  <div v-else>
    <div class="d-flex justify-end flex-wrap align-stretch">
      <RecipePageInfoCardImage
        v-if="landscape"
        :recipe="recipe"
        @image-updated="$emit('image-updated', $event)"
      />
      <v-card
        :width="landscape ? '100%' : '50%'"
        flat
        class="d-flex flex-column justify-center align-center"
      >
        <v-card-text class="w-100">
          <div class="d-flex flex-column align-center">
            <v-card-title class="text-h4 pa-0 text-wrap text-center">
              {{ recipe.name }}
            </v-card-title>
            <RecipeRating
              v-if="showRating"
              :key="recipe.slug"
              :model-value="recipe.rating"
              :recipe-id="recipe.id"
              :slug="recipe.slug"
            />
            <RecipeLastMade
              v-if="isOwnGroup"
              :recipe="recipe"
              :can-set-cover="canEdit"
              class="mt-3 mb-1"
              @image-updated="$emit('image-updated', $event)"
              @event-created="$emit('made-it')"
            />
          </div>
          <v-divider class="my-2" />
          <SafeMarkdown :source="recipe.description" class="my-3" />
          <v-divider v-if="recipe.description" />
          <v-container
            v-if="recipe.recipeYieldQuantity || recipe.recipeYield || recipe.prepTime || recipe.totalTime || recipe.performTime"
            class="d-flex flex-row flex-wrap justify-center"
          >
            <div
              v-if="recipe.recipeYieldQuantity || recipe.recipeYield"
              class="mx-6"
            >
              <v-row no-gutters>
                <v-col
                  v-if="recipe.recipeYieldQuantity || recipe.recipeYield"
                  cols="12"
                  class="d-flex flex-wrap justify-center"
                >
                  <RecipeYield
                    :yield-quantity="recipe.recipeYieldQuantity"
                    :yield-text="recipe.recipeYield"
                    :scale="recipeScale"
                    class="mb-4"
                  />
                </v-col>
              </v-row>
            </div>
            <div v-if="recipe.prepTime || recipe.totalTime || recipe.performTime" class="mx-6">
              <RecipeTimeCard
                container-class="d-flex flex-wrap justify-center"
                :prep-time="recipe.prepTime"
                :total-time="recipe.totalTime"
                :perform-time="recipe.performTime"
                class="mb-4"
              />
            </div>
          </v-container>
        </v-card-text>
      </v-card>
      <RecipePageInfoCardImage
        v-if="!landscape"
        :recipe="recipe"
        max-width="50%"
        class="my-auto"
        @image-updated="$emit('image-updated', $event)"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { useLoggedInState } from "~/composables/use-logged-in-state";
import RecipeRating from "~/components/Domain/Recipe/RecipeRating.vue";
import RecipeDialogShare from "~/components/Domain/Recipe/RecipeDialogShare.vue";
import RecipeLastMade from "~/components/Domain/Recipe/RecipeLastMade.vue";
import RecipeTimeCard from "~/components/Domain/Recipe/RecipeTimeCard.vue";
import RecipeYield from "~/components/Domain/Recipe/RecipeYield.vue";
import RecipePageInfoCardImage from "~/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageInfoCardImage.vue";
import type { Recipe } from "~/lib/api/types/recipe";
import type { NoUndefinedField } from "~/lib/api/types/non-generated";
import { useCopy } from "~/composables/use-copy";
import { madeAgo } from "~/composables/recipes/made-ago";
import { RecipeSheetKey } from "~/composables/recipe-page/recipe-sheet-context";

interface Props {
  recipe: NoUndefinedField<Recipe>;
  recipeScale?: number;
  landscape: boolean;
  /** Phone layout: hero photo with glass controls, details as pills. */
  compact?: boolean;
  canEdit?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  recipeScale: 1,
  compact: false,
  canEdit: false,
});

defineEmits<{
  "image-updated": [image: string];
  "made-it": [];
}>();

const i18n = useI18n();
const router = useRouter();
const route = useRoute();
const auth = useMealieAuth();
const { isOwnGroup } = useLoggedInState();
const { copyText } = useCopy();
const sheet = inject(RecipeSheetKey, null);

/** Back closes the sheet when the recipe is in one, otherwise steps back (or home). */
function goBack() {
  if (sheet) {
    sheet.close();
    return;
  }
  if (window.history.state?.back) {
    router.back();
    return;
  }
  const groupSlug = (route.params.groupSlug as string) || auth.user.value?.groupSlug || "";
  router.push(groupSlug ? `/g/${groupSlug}` : "/");
}

const shareOpen = ref(false);
// Mounted on first use and kept, so closing it still animates
const shareMounted = ref(false);

// A visitor on a share link has nothing to go back to: the app behind it needs a sign-in.
const canGoBack = ref(true);
onMounted(() => {
  canGoBack.value = isOwnGroup.value || !!sheet || !!window.history.state?.back;
});

// Visitors can't rate, so empty stars would only be noise.
const showRating = computed(() => isOwnGroup.value || !!props.recipe.rating);

async function share() {
  // Your own recipe page is private; the share sheet hands out a public link instead.
  if (isOwnGroup.value) {
    shareMounted.value = true;
    shareOpen.value = true;
    return;
  }
  // A visitor is already on the public link, so pass that on.
  const url = window.location.href;
  if (navigator.share) {
    try {
      await navigator.share({ title: props.recipe.name || "", url });
    }
    catch {
      // Dismissing the share sheet is not an error.
    }
    return;
  }
  copyText(url);
}

/** Reported by the hero's "I made this" once loaded; undefined until then. */
const lastMade = ref<string | null | undefined>(undefined);

const metaPills = computed(() => {
  const r = props.recipe;
  const pills: { key: string; text: string; quiet?: boolean }[] = [];

  const time = r.totalTime || r.performTime || r.prepTime;
  if (time) {
    pills.push({ key: "time", text: String(time) });
  }

  // Never invent a serving count: with no servings, fall back to the yield text or nothing.
  if (r.recipeServings && r.recipeServings > 0) {
    const amount = Math.round(r.recipeServings * props.recipeScale * 100) / 100;
    pills.push({ key: "serves", text: i18n.t("recipe.serves-amount", { amount }) });
  }
  else if (r.recipeYield) {
    pills.push({ key: "yield", text: r.recipeYield });
  }

  const calories = Number(r.nutrition?.calories);
  if (r.settings?.showNutrition && Number.isFinite(calories) && calories > 0) {
    pills.push({ key: "calories", text: `${Math.round(calories)} cal` });
  }

  if (lastMade.value !== undefined) {
    pills.push({ key: "made", text: madeAgo(lastMade.value) || "Not made yet", quiet: true });
  }
  return pills;
});
</script>

<style scoped>
.recipe-hero {
  position: relative;
}

.recipe-hero__controls {
  position: absolute;
  top: 22px;
  left: 16px;
  right: 16px;
  display: flex;
  justify-content: space-between;
  pointer-events: none;
}

.recipe-hero__controls > * {
  pointer-events: auto;
}

.recipe-hero__share {
  margin-left: auto;
  background: rgba(217, 130, 95, 0.55);
}

.recipe-hero__made {
  position: absolute;
  left: 50%;
  bottom: 16px;
  transform: translateX(-50%);
}

.recipe-intro {
  padding: 20px 16px 0;
}

.recipe-intro__title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.625rem;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.01em;
}

.recipe-intro__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 12px 0 4px;
}

.recipe-pill {
  padding: 6px 12px;
  border-radius: 16px;
  font-size: 0.8125rem;
  line-height: 1.2;
  background: rgba(var(--v-theme-on-surface), 0.08);
  border: 1px solid rgba(var(--v-theme-on-surface), 0.12);
}

.recipe-pill--quiet {
  color: rgba(var(--v-theme-on-surface), 0.7);
  background: transparent;
}

.recipe-intro__rating {
  margin-left: -6px;
}

.recipe-intro__made {
  align-items: flex-start;
  margin: 8px 0 4px;
}

.recipe-intro__desc {
  margin-top: 8px;
}
</style>
