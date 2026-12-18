<template>
  <div
    class="recipe-cover d-print-none"
    :class="{ 'recipe-cover--inset': !bleed && !$vuetify.display.xs }"
    :style="{ maxWidth: maxWidth, width: '100%' }"
  >
    <template v-if="canEdit">
      <input
        ref="cameraInput"
        type="file"
        accept="image/*"
        capture="environment"
        class="d-none"
        @change="onCameraPick"
      >
      <RecipeImagePickerDialog
        v-model="pickerOpen"
        :slug="recipe.slug"
        :recipe-name="recipe.name"
        @applied="onImageChanged"
      />
    </template>

    <v-img
      v-if="showImage"
      :key="imageKey"
      cover
      width="100%"
      :height="imageHeight"
      :src="recipeImageUrl"
      :alt="recipe.name"
      class="recipe-cover__img"
      @error="imageFailed = true"
    />

    <RecipeImageFallback
      v-else
      :name="recipe.name"
      :seed="recipe.slug || recipe.id"
      :height="imageHeight"
      class="recipe-cover__empty"
      :class="{ 'recipe-cover__empty--with-cta': canEdit }"
    >
      <div
        v-if="canEdit"
        class="recipe-cover__cta"
      >
        <p class="recipe-cover__cta-title">
          No photo yet
        </p>
        <p class="recipe-cover__cta-hint">
          Snap it when it hits the table, or let AI suggest a few.
        </p>
        <div class="recipe-cover__cta-actions">
          <v-btn
            rounded="lg"
            variant="flat"
            class="recipe-cover__btn recipe-cover__btn--primary"
            :loading="uploading"
            @click="openCamera"
          >
            <v-icon
              start
              :icon="mdiCamera"
            />
            Take a photo
          </v-btn>
          <v-btn
            rounded="lg"
            variant="outlined"
            class="recipe-cover__btn recipe-cover__btn--ghost"
            :disabled="uploading"
            @click="pickerOpen = true"
          >
            <v-icon
              start
              :icon="mdiCreation"
            />
            Generate options
          </v-btn>
        </div>
      </div>
    </RecipeImageFallback>
  </div>
</template>

<script setup lang="ts">
import { mdiCamera, mdiCreation } from "@mdi/js";
import RecipeImageFallback from "~/components/Domain/Recipe/RecipeImageFallback.vue";
import RecipeImagePickerDialog from "~/components/Domain/Recipe/RecipeImagePickerDialog.vue";
import { useStaticRoutes, useUserApi } from "~/composables/api";
import { useRecipePermissions } from "~/composables/recipes";
import { useLoggedInState } from "~/composables/use-logged-in-state";
import { alert } from "~/composables/use-toast";
import type { HouseholdSummary } from "~/lib/api/types/household";
import { usePageState, usePageUser } from "~/composables/recipe-page/shared-state";
import type { Recipe } from "~/lib/api/types/recipe";
import type { NoUndefinedField } from "~/lib/api/types/non-generated";

interface Props {
  recipe: NoUndefinedField<Recipe>;
  maxWidth?: string;
  /** Edge to edge, without the rounded inset card. */
  bleed?: boolean;
}
const props = withDefaults(defineProps<Props>(), {
  maxWidth: undefined,
  bleed: false,
});

const emit = defineEmits<{
  /** New image version; the page owns the recipe object and applies it. */
  "image-updated": [image: string];
}>();

const display = useDisplay();
const { recipeImage } = useStaticRoutes();
const { imageKey } = usePageState(props.recipe.slug);
const { user } = usePageUser();
const { isOwnGroup } = useLoggedInState();
const userApi = useUserApi();

const recipeHousehold = ref<HouseholdSummary>();
if (user.id) {
  userApi.households.getOne(props.recipe.householdId).then(({ data }) => {
    recipeHousehold.value = data || undefined;
  });
}
const { canEditRecipe } = useRecipePermissions(props.recipe, recipeHousehold, user);
const canEdit = computed(() => isOwnGroup.value && canEditRecipe.value);

const imageFailed = ref(false);
const showImage = computed(() => !!props.recipe.image && !imageFailed.value);

const imageHeight = computed(() => {
  if (display.xs.value) return 300;
  if (display.smAndDown.value) return 420;
  return 440;
});

// The hero is the page's centrepiece, so always load the full-size image.
const recipeImageUrl = computed(() => recipeImage(props.recipe.id, props.recipe.image, imageKey.value));

watch(recipeImageUrl, () => {
  imageFailed.value = false;
});

const cameraInput = ref<HTMLInputElement>();
const pickerOpen = ref(false);
const uploading = ref(false);

function openCamera() {
  cameraInput.value?.click();
}

async function onCameraPick(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  input.value = "";
  if (!file) {
    return;
  }
  uploading.value = true;
  try {
    const { data, error } = await userApi.recipes.updateImage(props.recipe.slug, file);
    if (error || !data?.image) {
      alert.error("Couldn't save that photo. Please try again.");
      return;
    }
    onImageChanged(data.image);
    alert.success("Cover photo added");
  }
  finally {
    uploading.value = false;
  }
}

function onImageChanged(image: string) {
  imageFailed.value = false;
  imageKey.value++;
  emit("image-updated", image);
}
</script>

<style scoped>
.recipe-cover {
  position: relative;
  overflow: hidden;
}

.recipe-cover--inset {
  border-radius: var(--ms-radius-xl);
  box-shadow: var(--ms-shadow-sm);
}

.recipe-cover__img {
  animation: cover-in 0.4s ease both;
}

@keyframes cover-in {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

/* Lift the monogram so the call to action has room underneath */
.recipe-cover__empty--with-cta :deep(.recipe-fallback__monogram) {
  align-self: flex-start;
  margin-top: 6%;
  font-size: clamp(1rem, 30cqmin, 7rem);
}

.recipe-cover__cta {
  position: absolute;
  inset: auto 0 0;
  padding: 48px 20px 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  color: #fff8ef;
  background: linear-gradient(to bottom, transparent, rgba(30, 22, 16, 0.55));
}

.recipe-cover__cta-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-weight: 600;
}

.recipe-cover__cta-hint {
  margin: 2px 0 14px;
  font-size: 0.9rem;
  opacity: 0.9;
  max-width: 32ch;
}

.recipe-cover__cta-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}

.recipe-cover__btn--primary {
  background: #fff8ef !important;
  color: #8a3a24 !important;
}

.recipe-cover__btn--ghost {
  color: #fff8ef !important;
  border-color: rgba(255, 248, 239, 0.75) !important;
}

@media (prefers-reduced-motion: reduce) {
  .recipe-cover__img {
    animation: none;
  }
}
</style>
