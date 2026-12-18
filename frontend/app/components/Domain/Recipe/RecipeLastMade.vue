<template>
  <div class="made-it">
    <v-bottom-sheet
      v-model="madeThisDialog"
      :inset="$vuetify.display.smAndUp"
      max-width="560"
      scrollable
    >
      <v-card
        class="made-sheet"
        :loading="madeThisFormLoading"
      >
        <div
          class="made-sheet__grabber"
          aria-hidden="true"
        />
        <div class="made-sheet__header">
          <p class="made-sheet__eyebrow">
            {{ $t("recipe.made-this") }}
          </p>
          <h2 class="made-sheet__title">
            {{ recipe.name }}
          </h2>
        </div>

        <v-card-text class="made-sheet__body">
          <!-- Photo: the camera is the main action -->
          <input
            ref="cameraInput"
            type="file"
            accept="image/*"
            capture="environment"
            class="d-none"
            @change="onPhotoPicked"
          >
          <input
            ref="libraryInput"
            type="file"
            accept="image/*"
            class="d-none"
            @change="onPhotoPicked"
          >
          <div
            v-if="!newTimelineEventImagePreviewUrl"
            class="made-sheet__photo-empty"
          >
            <button
              type="button"
              class="made-sheet__camera"
              @click="cameraInput?.click()"
            >
              <span class="made-sheet__camera-icon">
                <v-icon
                  :icon="mdiCamera"
                  size="30"
                />
              </span>
              <span class="made-sheet__camera-label">Snap the finished dish</span>
              <span class="made-sheet__camera-hint">Future you will thank you</span>
            </button>
            <v-btn
              variant="text"
              size="small"
              color="primary"
              @click="libraryInput?.click()"
            >
              <v-icon
                start
                :icon="mdiImageMultiple"
              />
              or choose from your photos
            </v-btn>
          </div>
          <div
            v-else
            class="made-sheet__photo"
          >
            <img
              :src="newTimelineEventImagePreviewUrl"
              alt="Your photo"
            >
            <div class="made-sheet__photo-actions">
              <v-btn
                size="small"
                rounded="lg"
                variant="flat"
                class="made-sheet__photo-btn"
                @click="cameraInput?.click()"
              >
                <v-icon
                  start
                  :icon="mdiCameraRetake"
                />
                Retake
              </v-btn>
              <v-btn
                size="small"
                rounded="lg"
                variant="flat"
                class="made-sheet__photo-btn"
                :aria-label="$t('recipe.remove-image')"
                @click="clearImage"
              >
                <v-icon :icon="mdiClose" />
              </v-btn>
            </div>
          </div>

          <v-switch
            v-if="newTimelineEventImage && canSetCover"
            v-model="useAsCover"
            color="primary"
            density="compact"
            inset
            hide-details
            class="made-sheet__cover"
            label="Use as cover photo"
          />

          <!-- Rating -->
          <div class="made-sheet__row">
            <span class="made-sheet__label">How was it?</span>
            <v-rating
              v-model="rating"
              hover
              clearable
              length="5"
              density="comfortable"
              active-color="secondary"
              color="secondary-lighten-3"
            />
          </div>

          <!-- Notes -->
          <v-textarea
            v-model="newTimelineEvent.eventMessage"
            label="Notes"
            placeholder="What would you change next time?"
            variant="outlined"
            rounded="lg"
            rows="3"
            auto-grow
            hide-details
            class="mt-2"
          />

          <!-- Date -->
          <div class="made-sheet__row mt-3">
            <span class="made-sheet__label">When</span>
            <v-menu
              v-model="datePickerMenu"
              :close-on-content-click="false"
              transition="scale-transition"
              max-width="290px"
            >
              <template #activator="{ props: activatorProps }">
                <v-chip
                  v-bind="activatorProps"
                  :prepend-icon="$globals.icons.calendar"
                  variant="tonal"
                  color="primary"
                >
                  {{ madeOnLabel }}
                </v-chip>
              </template>
              <v-date-picker
                v-model="newTimelineEventTimestamp"
                hide-header
                :max="new Date()"
                :first-day-of-week="firstDayOfWeek"
                :local="$i18n.locale"
                @update:model-value="datePickerMenu = false"
              />
            </v-menu>
          </div>

          <div
            v-if="childRecipes?.length"
            class="mt-4"
          >
            <p class="made-sheet__label mb-1">
              {{ $t('recipe.include-linked-recipes') }}
            </p>
            <v-checkbox
              v-for="(childRecipe, i) in childRecipes"
              :key="childRecipe.recipeId + i"
              v-model="childRecipe.checked"
              hide-details
              density="compact"
              :label="childRecipe.name"
              color="secondary"
            />
          </div>
        </v-card-text>

        <v-card-actions class="made-sheet__actions">
          <v-btn
            variant="text"
            :disabled="madeThisFormLoading"
            @click="madeThisDialog = false"
          >
            {{ $t("general.cancel") }}
          </v-btn>
          <v-spacer />
          <v-btn
            color="primary"
            variant="flat"
            size="large"
            rounded="lg"
            :loading="madeThisFormLoading"
            @click="createTimelineEvent"
          >
            <v-icon
              start
              :icon="$globals.icons.check"
            />
            Save
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-bottom-sheet>

    <!-- Over the cover photo: a terracotta glass pill; the date is shown by the parent -->
    <button
      v-if="variant === 'hero'"
      type="button"
      class="made-it__hero glass glass--tinted"
      @click="madeThisDialog = true"
    >
      <v-icon
        size="20"
        :icon="mdiCameraOutline"
      />
      {{ $t("recipe.made-this") }}
    </button>
    <v-btn
      v-else
      color="primary"
      variant="flat"
      size="large"
      rounded="pill"
      class="made-it__btn"
      @click="madeThisDialog = true"
    >
      <v-icon
        start
        :icon="mdiCamera"
      />
      {{ $t("recipe.made-this") }}
    </v-btn>
    <p
      v-if="lastMadeReady && variant !== 'hero'"
      class="made-it__last"
    >
      {{ lastMade ? `${$t("general.last-made")} ${$d(new Date(lastMade))}` : "Not made yet" }}
    </p>
  </div>
</template>

<script setup lang="ts">
import { mdiCamera, mdiCameraOutline, mdiCameraRetake, mdiClose, mdiImageMultiple } from "@mdi/js";
import { whenever } from "@vueuse/core";
import { formatISO, isToday, isYesterday } from "date-fns";
import { useUserApi } from "~/composables/api";
import { alert } from "~/composables/use-toast";
import { useHouseholdSelf } from "~/composables/use-households";
import { useUserSelfRatings } from "~/composables/use-users";
import type { Recipe, RecipeTimelineEventIn, RecipeTimelineEventOut } from "~/lib/api/types/recipe";

const props = withDefaults(defineProps<{
  recipe: Recipe;
  /** The user may replace the recipe's cover image. */
  canSetCover?: boolean;
  /** "hero": a glass pill for the cover photo, without the last-made line. */
  variant?: "default" | "hero";
}>(), {
  canSetCover: false,
  variant: "default",
});
const emit = defineEmits<{
  eventCreated: [event: RecipeTimelineEventOut];
  /** New recipe image version after "Use as cover photo". */
  imageUpdated: [image: string];
  /** This household's last-made date once known (null when never made), and after each save. */
  lastMade: [date: string | null];
}>();

const madeThisDialog = ref(false);
const userApi = useUserApi();
const { household } = useHouseholdSelf();
const { userRatings, setRating } = useUserSelfRatings();
const i18n = useI18n();
const auth = useMealieAuth();
const newTimelineEvent = ref<RecipeTimelineEventIn>({
  subject: "",
  eventType: "comment",
  eventMessage: "",
  timestamp: undefined,
  recipeId: props.recipe?.id || "",
});
const newTimelineEventImage = ref<Blob | File>();
const newTimelineEventImageName = ref<string>("");
const newTimelineEventImagePreviewUrl = ref<string>();
const newTimelineEventTimestamp = ref<Date>(new Date());
const newTimelineEventTimestampString = computed(() => {
  return formatISO(newTimelineEventTimestamp.value, { representation: "date" });
});

const cameraInput = ref<HTMLInputElement>();
const libraryInput = ref<HTMLInputElement>();
const useAsCover = ref(false);

const existingRating = computed(() => userRatings.value.find(r => r.recipeId === props.recipe.id)?.rating || 0);
const rating = ref(0);

const madeOnLabel = computed(() => {
  const date = newTimelineEventTimestamp.value;
  if (isToday(date)) return "Today";
  if (isYesterday(date)) return "Yesterday";
  return i18n.d(date);
});

const lastMade = ref(props.recipe.lastMade);
const lastMadeReady = ref(false);
onMounted(async () => {
  if (!auth.user?.value?.householdSlug) {
    lastMade.value = props.recipe.lastMade;
  }
  else {
    const { data } = await userApi.households.getCurrentUserHouseholdRecipe(props.recipe.slug || "");
    lastMade.value = data?.lastMade;
  }

  lastMadeReady.value = true;
});

watch([lastMade, lastMadeReady], () => {
  if (lastMadeReady.value) {
    emit("lastMade", lastMade.value || null);
  }
});

const childRecipes = ref<(Recipe & { checked: boolean; recipeId: string })[]>([]);
function buildChildRecipes() {
  childRecipes.value = (props.recipe.recipeIngredient || [])
    .filter(ingredient => !!ingredient.referencedRecipe)
    .map(ingredient => ({
      checked: false,
      recipeId: ingredient.referencedRecipe!.id || "",
      ...ingredient.referencedRecipe!,
    }));
}

whenever(
  () => madeThisDialog.value,
  () => {
    // Set timestamp to now
    newTimelineEventTimestamp.value = new Date();
    rating.value = existingRating.value;
    useAsCover.value = !props.recipe.image;
    buildChildRecipes();
  },
);

const firstDayOfWeek = computed(() => {
  return household.value?.preferences?.firstDayOfWeek || 0;
});

function clearImage() {
  if (newTimelineEventImagePreviewUrl.value) {
    URL.revokeObjectURL(newTimelineEventImagePreviewUrl.value);
  }
  newTimelineEventImage.value = undefined;
  newTimelineEventImageName.value = "";
  newTimelineEventImagePreviewUrl.value = undefined;
}

function onPhotoPicked(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  input.value = "";
  if (!file) {
    return;
  }
  clearImage();
  newTimelineEventImage.value = file;
  newTimelineEventImageName.value = file.name || "photo.jpg";
  newTimelineEventImagePreviewUrl.value = URL.createObjectURL(file);
}

const datePickerMenu = ref(false);
const madeThisFormLoading = ref(false);

function resetMadeThisForm() {
  madeThisFormLoading.value = false;

  newTimelineEvent.value.eventMessage = "";
  newTimelineEvent.value.timestamp = undefined;
  clearImage();
  madeThisDialog.value = false;
}

async function setCoverImage(): Promise<boolean> {
  if (!(useAsCover.value && props.canSetCover && newTimelineEventImage.value && props.recipe.slug)) {
    return true;
  }
  const file = newTimelineEventImage.value instanceof File
    ? newTimelineEventImage.value
    : new File([newTimelineEventImage.value], newTimelineEventImageName.value || "photo.jpg");
  const { data, error } = await userApi.recipes.updateImage(props.recipe.slug, file);
  if (error || !data?.image) {
    console.error("Failed to set cover image:", error);
    return false;
  }
  emit("imageUpdated", data.image);
  return true;
}

async function createTimelineEvent() {
  if (!(newTimelineEventTimestampString.value && props.recipe?.id && props.recipe?.slug)) {
    return;
  }

  madeThisFormLoading.value = true;

  newTimelineEvent.value.recipeId = props.recipe.id;
  // Note: auth.user is now a ref
  newTimelineEvent.value.subject = i18n.t("recipe.user-made-this", { user: auth.user.value?.fullName });

  // the user only selects the date, so we set the time to end of day local time
  // we choose the end of day so it always comes after "new recipe" events
  newTimelineEvent.value.timestamp = new Date(newTimelineEventTimestampString.value + "T23:59:59").toISOString();

  let newEvent: RecipeTimelineEventOut | null = null;
  try {
    const eventResponse = await userApi.recipes.createTimelineEvent(newTimelineEvent.value);
    newEvent = eventResponse.data;
    if (!newEvent) {
      throw new Error("No event created");
    }
  }
  catch (error) {
    console.error("Failed to create timeline event:", error);
    alert.error(i18n.t("recipe.failed-to-add-to-timeline"));
    resetMadeThisForm();
    return;
  }

  // we also update the recipe's last made value
  if (!lastMade.value || newTimelineEvent.value.timestamp > lastMade.value) {
    try {
      lastMade.value = newTimelineEvent.value.timestamp;
      await userApi.recipes.updateLastMade(props.recipe.slug, newTimelineEvent.value.timestamp);
    }
    catch (error) {
      console.error("Failed to update last made date:", error);
      alert.error(i18n.t("recipe.failed-to-update-recipe"));
    }
  }

  for (const childRecipe of childRecipes.value) {
    if (!childRecipe.checked) {
      continue;
    }

    const childTimelineEvent = {
      ...newTimelineEvent.value,
      recipeId: childRecipe.recipeId,
      eventMessage: i18n.t("recipe.made-for-recipe", { recipe: childRecipe.name }),
      image: undefined,
    };
    try {
      await userApi.recipes.createTimelineEvent(childTimelineEvent);
    }
    catch (error) {
      console.error(`Failed to create timeline event for child recipe ${childRecipe.slug}:`, error);
    }

    if (
      newTimelineEvent.value.timestamp
      && (!childRecipe.lastMade || newTimelineEvent.value.timestamp > childRecipe.lastMade)
    ) {
      try {
        await userApi.recipes.updateLastMade(childRecipe.slug || "", newTimelineEvent.value.timestamp);
      }
      catch (error) {
        console.error(`Failed to update last made date for child recipe ${childRecipe.slug}:`, error);
      }
    }
  }

  if (rating.value && rating.value !== existingRating.value) {
    try {
      await setRating(props.recipe.slug, rating.value, null);
    }
    catch (error) {
      console.error("Failed to save rating:", error);
    }
  }

  // update the image, if provided
  let imageError = false;
  if (newTimelineEventImage.value) {
    try {
      const imageResponse = await userApi.recipes.updateTimelineEventImage(
        newEvent.id,
        newTimelineEventImage.value,
        newTimelineEventImageName.value,
      );
      if (imageResponse.data) {
        newEvent.image = imageResponse.data.image;
      }
    }
    catch (error) {
      imageError = true;
      console.error("Failed to upload image for timeline event:", error);
    }
    if (!(await setCoverImage())) {
      imageError = true;
    }
  }
  if (imageError) {
    alert.error(i18n.t("recipe.added-to-timeline-but-failed-to-add-image"));
  }
  else {
    alert.success(i18n.t("recipe.added-to-timeline"));
  }

  resetMadeThisForm();
  emit("eventCreated", newEvent);
}
</script>

<style scoped>
.made-it {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.made-it__btn {
  padding-inline: 28px !important;
  box-shadow: 0 6px 18px rgba(var(--v-theme-primary), 0.28);
}

.made-it__hero {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 46px;
  padding: 0 20px;
  border-radius: 23px;
  font: inherit;
  font-size: 0.9375rem;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.15s ease;
}

.made-it__hero:active {
  transform: scale(0.96);
}

.made-it__hero:focus-visible {
  outline: 2px solid #fff8ef;
  outline-offset: 3px;
}

.made-it__last {
  margin: 0;
  font-size: 0.82rem;
  color: rgba(var(--v-theme-on-surface), 0.6);
}

.made-sheet {
  border-radius: var(--ms-radius-xl) var(--ms-radius-xl) 0 0 !important;
  max-height: 92vh;
}

.made-sheet__grabber {
  width: 40px;
  height: 4px;
  border-radius: 2px;
  margin: 10px auto 0;
  background: rgba(var(--v-theme-on-surface), 0.2);
}

.made-sheet__header {
  padding: 10px 24px 0;
}

.made-sheet__eyebrow {
  margin: 0;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: rgb(var(--v-theme-primary));
}

.made-sheet__title {
  margin: 2px 0 0;
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 600;
  line-height: 1.2;
}

.made-sheet__body {
  padding: 14px 24px 8px !important;
}

.made-sheet__photo-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.made-sheet__camera {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 22px 16px;
  border: 2px dashed rgba(var(--v-theme-primary), 0.45);
  border-radius: var(--ms-radius-lg);
  background: rgba(var(--v-theme-primary), 0.05);
  color: inherit;
  cursor: pointer;
  transition:
    background 0.15s ease,
    border-color 0.15s ease;
}

.made-sheet__camera:hover,
.made-sheet__camera:focus-visible {
  background: rgba(var(--v-theme-primary), 0.1);
  border-color: rgb(var(--v-theme-primary));
  outline: none;
}

.made-sheet__camera-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 60px;
  margin-bottom: 4px;
  border-radius: 50%;
  color: #fff;
  background: rgb(var(--v-theme-primary));
  box-shadow: 0 6px 16px rgba(var(--v-theme-primary), 0.35);
}

.made-sheet__camera-label {
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 600;
}

.made-sheet__camera-hint {
  font-size: 0.82rem;
  color: rgba(var(--v-theme-on-surface), 0.6);
}

.made-sheet__photo {
  position: relative;
  border-radius: var(--ms-radius-lg);
  overflow: hidden;
  aspect-ratio: 4 / 3;
  background: rgba(var(--v-theme-on-surface), 0.06);
}

.made-sheet__photo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.made-sheet__photo-actions {
  position: absolute;
  right: 10px;
  bottom: 10px;
  display: flex;
  gap: 8px;
}

.made-sheet__photo-btn {
  background: rgba(var(--v-theme-surface), 0.92) !important;
  backdrop-filter: blur(4px);
}

.made-sheet__cover {
  margin-top: 6px;
}

.made-sheet__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 10px;
}

.made-sheet__label {
  font-weight: 600;
  font-size: 0.95rem;
}

.made-sheet__actions {
  padding: 8px 16px 16px;
}
</style>
