<template>
  <div>
    <BaseDialog
      v-model="discardDialog"
      :title="$t('general.discard-changes')"
      color="warning"
      :icon="$globals.icons.alertCircle"
      can-confirm
      @confirm="confirmDiscard"
      @cancel="cancelDiscard"
    >
      <v-card-text>
        {{ $t("general.discard-changes-description") }}
      </v-card-text>
    </BaseDialog>
    <RecipePageParseDialog
      :model-value="isParsing"
      :ingredients="recipe.recipeIngredient"
      :width="$vuetify.display.smAndDown ? '100%' : '80%'"
      @update:model-value="toggleIsParsing"
      @save="saveParsedIngredients"
    />
    <RecipePageEditorSettings
      v-model="settingsOpen"
      v-model:recipe="recipe"
    />
    <v-container v-show="!isCookMode" key="recipe-page" class="px-0" :class="{ 'pa-0': $vuetify.display.smAndDown }">
      <!-- Keyed by mode so the whole subtree remounts on view<->edit, guaranteeing
           slot re-render and a clean entrance for the editor's staggered animations. -->
      <v-card :key="isEditMode ? 'editor' : 'viewer'" flat class="d-print-none" :class="{ 'recipe-editor': isEditMode }">
        <RecipePageHeader
          v-if="!isEditMode"
          :recipe="recipe"
          :recipe-scale="scale"
          :landscape="landscape"
          :compact="compact"
          @save="saveRecipe"
          @delete="deleteRecipe"
          @close="closeEditor"
          @image-updated="onViewImageUpdated"
          @made-it="lessonsKey++"
        />
        <RecipePageEditorBar
          v-if="isEditMode"
          :name="recipe.name || ''"
          :dirty="isDirty"
          :save-state="saveState"
          :is-json-mode="isEditJSON"
          @save="saveRecipe"
          @close="closeEditor"
          @delete="deleteRecipe"
          @toggle-json="toggleEditMode"
          @open-settings="settingsOpen = true"
        />
        <RecipeJsonEditor
          v-if="isEditJSON"
          v-model="recipe"
          class="mt-10"
          mode="text"
          :main-menu-bar="false"
        />
        <v-card-text v-else>
          <!--
            This is where most of the main content is rendered. Some components include state for both Edit and View modes
            which is why some have explicit v-if statements and others use the composition API to determine and manage
            the shared state internally.

            The global recipe object is shared down the tree of components and _is_ mutated by child components. This is
            some-what of a hack of the system and goes against the principles of Vue, but it _does_ seem to work and streamline
            a significant amount of prop management. When we move to Vue 3 and have access to some of the newer API's the plan to update this
            data management and mutation system we're using.
          -->
          <RecipePageEditorHero
            v-if="isEditForm"
            v-model="recipe"
            class="editor-section mb-6"
            style="--editor-stagger: 0"
            @image-updated="syncImageSnapshot"
          />
          <div
            v-if="isEditMode"
            class="editor-section"
            style="--editor-stagger: 1"
          >
            <RecipePageInfoEditor v-model="recipe" />
          </div>
          <RecipeEditorIngredients
            v-if="isEditForm"
            v-model="recipe"
            class="editor-section mt-6"
            style="--editor-stagger: 2"
          />
          <RecipeEditorNutrition
            v-if="isEditForm"
            v-model="recipe"
            class="editor-section mt-6"
            style="--editor-stagger: 2"
          />
          <div v-if="!isEditMode">
            <RecipeCookingLessons
              v-if="isOwnGroup"
              :slug="recipe.slug"
              :refresh-key="lessonsKey"
            />
            <RecipePageScale
              v-if="!useTabs"
              v-model="scale"
              :recipe="recipe"
            />
          </div>

          <!-- Phone: Ingredients / Steps / Nutrition as a segmented switcher -->
          <template v-if="useTabs">
            <div
              ref="segBar"
              class="recipe-seg"
              role="tablist"
              aria-label="Recipe sections"
            >
              <span
                class="recipe-seg__pill"
                :style="segPillStyle"
                aria-hidden="true"
              />
              <button
                v-for="tab in tabs"
                :id="`recipe-tab-${tab.key}`"
                :key="tab.key"
                type="button"
                role="tab"
                class="recipe-seg__tab"
                :class="{ 'recipe-seg__tab--on': activeTab === tab.key }"
                :aria-selected="activeTab === tab.key"
                :aria-controls="`recipe-panel-${tab.key}`"
                @click="activeTab = tab.key"
              >
                {{ tab.label }}
              </button>
            </div>
            <Transition :name="segTransition">
              <div
                v-show="activeTab === 'ingredients'"
                id="recipe-panel-ingredients"
                role="tabpanel"
                aria-labelledby="recipe-tab-ingredients"
              >
                <!-- Scaling only changes the ingredients, so its control lives with them -->
                <RecipePageScale v-model="scale" :recipe="recipe" />
                <RecipePageIngredientToolsView :recipe="recipe" :scale="scale" />
              </div>
            </Transition>
            <Transition :name="segTransition">
              <div
                v-show="activeTab === 'steps'"
                id="recipe-panel-steps"
                role="tabpanel"
                aria-labelledby="recipe-tab-steps"
              >
                <RecipePageInstructions
                  v-model="recipe.recipeInstructions"
                  v-model:assets="recipe.assets"
                  :recipe="recipe"
                  :scale="scale"
                />
              </div>
            </Transition>
            <Transition :name="segTransition">
              <div
                v-if="showNutritionTab"
                v-show="activeTab === 'nutrition'"
                id="recipe-panel-nutrition"
                role="tabpanel"
                aria-labelledby="recipe-tab-nutrition"
              >
                <RecipeNutritionPanel v-model="recipe" class="mt-0" />
              </div>
            </Transition>
            <RecipePageOrganizers v-model="recipe" hide-nutrition @item-selected="chipClicked" />
            <RecipeNotes v-model="recipe.notes" :edit="false" />
          </template>

          <!--
            This section contains the 2 column layout for the recipe steps and other content.
          -->
          <v-row v-else>
            <!--
              The left column is conditionally rendered based on cook mode.
            -->
            <v-col
              v-if="!isCookMode || isEditForm"
              cols="12"
              sm="12"
              md="4"
              :class="$vuetify.display.mdAndUp ? 'border-e-thin' : null"
            >
              <RecipePageIngredientToolsView v-if="!isEditForm" :recipe="recipe" :scale="scale" class="pr-2" />
              <RecipePageOrganizers v-if="$vuetify.display.mdAndUp" v-model="recipe" class="pr-2" @item-selected="chipClicked" />
            </v-col>
            <!--
              the right column is always rendered, but it's layout width is determined by where the left column is
              rendered.
            -->
            <v-col cols="12" sm="12" :md="8 + (isCookMode ? 1 : 0) * 4">
              <RecipePageInstructions
                v-if="!isEditForm"
                v-model="recipe.recipeInstructions"
                v-model:assets="recipe.assets"
                :recipe="recipe"
                :scale="scale"
              />
              <RecipeEditorSteps
                v-else
                v-model="recipe.recipeInstructions"
                v-model:assets="recipe.assets"
                :recipe="recipe"
                class="editor-section"
                style="--editor-stagger: 3"
              />
              <div v-if="!$vuetify.display.mdAndUp">
                <RecipePageOrganizers v-model="recipe" />
              </div>
              <RecipeNotes v-model="recipe.notes" :edit="isEditForm" />
            </v-col>
          </v-row>
          <RecipePageFooter v-model="recipe" />
        </v-card-text>
      </v-card>
      <WakelockSwitch />
      <RecipePageComments
        v-if="!recipe.settings?.disableComments && !isEditForm && !isCookMode"
        v-model="recipe"
        class="px-1 my-4 d-print-none"
      />
      <RecipePrintContainer :recipe="recipe" :scale="scale" />
    </v-container>
    <!-- Cook mode displayes two columns with ingredients and instructions side by side, each being scrolled individually, allowing to view both at the same time -->
    <!-- The calc is to account for the navabar height (48px) -->
    <v-sheet
      v-show="isCookMode && !hasLinkedIngredients"
      key="cookmode"
      :height="$vuetify.display.smAndUp ? 'calc(100vh - 48px)' : 'auto'"
      class-name="overflow-hidden"
    >
      <!-- the calc is to account for the toolbar a more dynamic solution could be needed  -->
      <v-row style="height: 100%" no-gutters class="overflow-hidden">
        <v-col cols="12" sm="5" class="overflow-y-auto pl-4 pr-3 py-2" style="height: 100%">
          <RecipeCookingLessons
            v-if="isOwnGroup && isCookMode"
            :slug="recipe.slug"
            :refresh-key="lessonsKey"
            class="mt-2"
          />
          <div class="d-flex align-center">
            <RecipePageScale v-model="scale" :recipe="recipe" />
          </div>
          <RecipePageIngredientToolsView
            v-if="!isEditForm"
            :recipe="recipe"
            :scale="scale"
            :is-cook-mode="isCookMode"
          />
          <v-divider />
        </v-col>
        <v-col
          class="overflow-y-auto"
          :class="$vuetify.display.smAndDown ? 'py-2': 'py-6'"
          style="height: 100%"
          cols="12"
          sm="7"
        >
          <h2 class="text-h5 px-4 font-weight-medium opacity-80">
            {{ $t('recipe.instructions') }}
          </h2>
          <RecipePageInstructions
            v-model="recipe.recipeInstructions"
            v-model:assets="recipe.assets"
            class="overflow-y-hidden px-4"
            :recipe="recipe"
            :scale="scale"
          />
        </v-col>
      </v-row>
    </v-sheet>
    <v-sheet v-show="isCookMode && hasLinkedIngredients">
      <div class="mt-2 px-2 px-md-4">
        <RecipeCookingLessons
          v-if="isOwnGroup && isCookMode"
          :slug="recipe.slug"
          :refresh-key="lessonsKey"
        />
        <RecipePageScale v-model="scale" :recipe="recipe" />
      </div>
      <RecipePageInstructions
        v-model="recipe.recipeInstructions"
        v-model:assets="recipe.assets"
        class="overflow-y-hidden mt-n5 px-2 px-md-4"
        :recipe="recipe"
        :scale="scale"
      />

      <div v-if="notLinkedIngredients.length > 0" class="px-2 px-md-4 pb-4">
        <v-divider />
        <v-card flat>
          <v-card-title>{{ $t("recipe.not-linked-ingredients") }}</v-card-title>
          <RecipeIngredients
            :value="notLinkedIngredients"
            :scale="scale"
            :is-cook-mode="isCookMode"
          />
        </v-card>
      </div>
    </v-sheet>
    <v-btn
      v-if="isCookMode"
      icon
      color="primary"
      style="position: fixed; right: 12px; top: 60px"
      @click="toggleCookMode()"
    >
      <v-icon>{{ $globals.icons.close }}</v-icon>
    </v-btn>
  </div>
</template>

<script setup lang="ts">
import { invoke, until, watchDebounced } from "@vueuse/core";
import type { RouteLocationNormalized } from "vue-router";
import RecipeIngredients from "../RecipeIngredients.vue";
import RecipePageEditorBar from "./RecipePageParts/RecipePageEditorBar.vue";
import RecipePageEditorHero from "./RecipePageParts/RecipePageEditorHero.vue";
import RecipePageEditorSettings from "./RecipePageParts/RecipePageEditorSettings.vue";
import RecipePageFooter from "./RecipePageParts/RecipePageFooter.vue";
import RecipePageHeader from "./RecipePageParts/RecipePageHeader.vue";
import RecipeEditorIngredients from "./RecipePageParts/RecipeEditorIngredients.vue";
import RecipeEditorNutrition from "./RecipePageParts/RecipeEditorNutrition.vue";
import RecipePageIngredientToolsView from "./RecipePageParts/RecipePageIngredientToolsView.vue";
import RecipePageInstructions from "./RecipePageParts/RecipePageInstructions.vue";
import RecipePageOrganizers from "./RecipePageParts/RecipePageOrganizers.vue";
import RecipePageParseDialog from "./RecipePageParts/RecipePageParseDialog.vue";
import RecipePageScale from "./RecipePageParts/RecipePageScale.vue";
import RecipePageInfoEditor from "./RecipePageParts/RecipePageInfoEditor.vue";
import RecipePageComments from "./RecipePageParts/RecipePageComments.vue";
import RecipeCookingLessons from "./RecipePageParts/RecipeCookingLessons.vue";
import RecipePrintContainer from "~/components/Domain/Recipe/RecipePrintContainer.vue";
import {
  clearPageState,
  PageMode,
  usePageState,
} from "~/composables/recipe-page/shared-state";
import type { NoUndefinedField } from "~/lib/api/types/non-generated";
import type { Recipe, RecipeCategory, RecipeIngredient, RecipeTag, RecipeTool } from "~/lib/api/types/recipe";
import { useRouteQuery } from "~/composables/use-router";
import { useUserApi } from "~/composables/api";
import { deepCopy } from "~/composables/use-utils";
import RecipeEditorSteps from "./RecipePageParts/RecipeEditorSteps.vue";
import RecipeNotes from "~/components/Domain/Recipe/RecipeNotes.vue";
import RecipeNutritionPanel from "~/components/Domain/Recipe/RecipeNutritionPanel.vue";
import { useLoggedInState } from "~/composables/use-logged-in-state";
import { useNavigationWarning } from "~/composables/use-navigation-warning";

const recipe = defineModel<NoUndefinedField<Recipe>>({ required: true });

const display = useDisplay();
const i18n = useI18n();
const auth = useMealieAuth();
const route = useRoute();
const { isOwnGroup } = useLoggedInState();

const groupSlug = computed(() => (route.params.groupSlug as string) || auth.user?.value?.groupSlug || "");

const router = useRouter();
const api = useUserApi();
const { setMode, isEditForm, isEditJSON, isCookMode, isEditMode, isParsing, toggleCookMode, toggleIsParsing, toggleEditMode, saveState, isDirty }
  = usePageState(recipe.value.slug);
const { deactivateNavigationWarning } = useNavigationWarning();
const notLinkedIngredients = computed(() => {
  return recipe.value.recipeIngredient.filter((ingredient) => {
    return !recipe.value.recipeInstructions.some(step =>
      step.ingredientReferences?.map(ref => ref.referenceId).includes(ingredient.referenceId),
    );
  });
});

/** =============================================================
 * Recipe Snapshot on Mount
 * this is used to determine if the recipe has been changed since the last save
 * and prompts the user to save if they have unsaved changes.
 */
const originalRecipe = ref<Recipe | null>(null);
const discardDialog = ref(false);
const pendingRoute = ref<RouteLocationNormalized | null>(null);
const settingsOpen = ref(false);

useSaveShortcut(
  () => saveRecipe(),
  () => isEditMode.value && !discardDialog.value && !isParsing.value && !settingsOpen.value,
);

invoke(async () => {
  await until(recipe.value).not.toBeNull();
  originalRecipe.value = deepCopy(recipe.value);
});

function hasUnsavedChanges(): boolean {
  if (originalRecipe.value === null) {
    return false;
  }
  return JSON.stringify(recipe.value) !== JSON.stringify(originalRecipe.value);
}

// Debounced mirror of hasUnsavedChanges for UI (the dirty dot); guards keep
// using the synchronous compare so a fast edit→cancel is never missed.
watchDebounced(
  recipe,
  () => {
    isDirty.value = hasUnsavedChanges();
  },
  { debounce: 400, deep: true },
);

// Keep the dirty indicator honest for image operations, which persist
// immediately via their own endpoints rather than through saveRecipe.
function syncImageSnapshot() {
  if (originalRecipe.value) {
    originalRecipe.value.image = recipe.value.image;
    isDirty.value = hasUnsavedChanges();
  }
}

// View-mode image changes ("Take a photo", AI picker, "Use as cover photo")
// are already saved server-side; mirror the new version into the page.
function onViewImageUpdated(image: string) {
  recipe.value.image = image;
  syncImageSnapshot();
}

const lessonsKey = ref(0);

function restoreOriginalRecipe() {
  if (originalRecipe.value) {
    recipe.value = deepCopy(originalRecipe.value) as NoUndefinedField<Recipe>;
  }
}

function closeEditor() {
  if (hasUnsavedChanges()) {
    pendingRoute.value = null;
    discardDialog.value = true;
  }
  else {
    setMode(PageMode.VIEW);
  }
}

function confirmDiscard() {
  restoreOriginalRecipe();
  discardDialog.value = false;

  if (pendingRoute.value) {
    const destination = pendingRoute.value;
    pendingRoute.value = null;
    router.push(destination);
  }
  else {
    setMode(PageMode.VIEW);
  }
}

function cancelDiscard() {
  discardDialog.value = false;
  pendingRoute.value = null;
}

onBeforeRouteLeave((to) => {
  if (isEditMode.value && hasUnsavedChanges()) {
    pendingRoute.value = to;
    discardDialog.value = true;
    return false;
  }
});

onUnmounted(() => {
  deactivateNavigationWarning();
  toggleCookMode();
  clearPageState(recipe.value.slug || "");
});
const hasLinkedIngredients = computed(() => {
  return recipe.value.recipeInstructions.some(
    step => step.ingredientReferences && step.ingredientReferences.length > 0,
  );
});
/** =============================================================
 * Set State onMounted
 */

type BooleanString = "true" | "false" | "";

const paramsEdit = useRouteQuery<BooleanString>("edit", "");
const paramsParse = useRouteQuery<BooleanString>("parse", "");

onMounted(() => {
  if (paramsEdit.value === "true" && isOwnGroup.value) {
    setMode(PageMode.EDIT);
  }

  if (paramsParse.value === "true" && isOwnGroup.value) {
    toggleIsParsing(true);
  }
});

// When set, the isEditMode watcher skips its URL cleanup because saveRecipe
// is navigating to a new slug that naturally omits ?edit=true.
const isNavigatingAfterRename = ref(false);

watch(isEditMode, (newVal) => {
  if (!newVal) {
    if (isNavigatingAfterRename.value) {
      isNavigatingAfterRename.value = false;
      return;
    }
    paramsEdit.value = undefined;
  }
});

watch(isParsing, () => {
  if (!isParsing.value) {
    paramsParse.value = undefined;
  }
});

/** =============================================================
 * Recipe Save Delete
 */

async function saveRecipe() {
  if (saveState.value !== "idle") {
    return;
  }
  saveState.value = "saving";

  const { data, error } = await api.recipes.updateOne(recipe.value.slug, recipe.value);

  if (error) {
    saveState.value = "error";
    setTimeout(() => (saveState.value = "idle"), 600);
    return;
  }

  if (data?.slug) {
    recipe.value = data as NoUndefinedField<Recipe>;
    originalRecipe.value = deepCopy(recipe.value);
  }
  isDirty.value = false;
  saveState.value = "success";

  // Let the "Saved" beat land before flipping back to view mode.
  setTimeout(() => {
    if (data?.slug && data.slug !== route.params.slug) {
      isNavigatingAfterRename.value = true;
    }
    setMode(PageMode.VIEW);
    if (data?.slug && data.slug !== route.params.slug) {
      router.replace(`/g/${groupSlug.value}/r/` + data.slug);
    }
    saveState.value = "idle";
  }, 900);
}

async function saveParsedIngredients(ingredients: NoUndefinedField<RecipeIngredient[]>) {
  recipe.value.recipeIngredient = ingredients;
  await saveRecipe();
  toggleIsParsing(false);
}

async function deleteRecipe() {
  const { data } = await api.recipes.deleteOne(recipe.value.slug);
  if (data?.slug) {
    router.push(`/g/${groupSlug.value}`);
  }
}

/** =============================================================
 * View Preferences
 */

/** Phone and small tablet: photo-first hero, pills and a segmented switcher. */
const compact = computed(() => display.smAndDown.value);

const landscape = computed(() => {
  const preferLandscape = recipe.value.settings?.landscapeView;

  if (preferLandscape) {
    return true;
  }
  else if (compact.value) {
    return true;
  }

  return false;
});

type RecipeTab = "ingredients" | "steps" | "nutrition";
const activeTab = ref<RecipeTab>("ingredients");
const useTabs = computed(() => compact.value && !isEditMode.value && !isCookMode.value);
const segBar = ref<HTMLElement | null>(null);
const { style: segPillStyle } = useSlidingIndicator(segBar, ".recipe-seg__tab--on", () => [activeTab.value, useTabs.value]);

// The new section slides in from the side of the tab you moved towards.
const tabOrder: RecipeTab[] = ["ingredients", "steps", "nutrition"];
const segTransition = ref("recipe-seg-next");
watch(activeTab, (to, from) => {
  segTransition.value = tabOrder.indexOf(to) >= tabOrder.indexOf(from) ? "recipe-seg-next" : "recipe-seg-prev";
}, { flush: "sync" });

// Mirrors when the nutrition panel has something to show (values, or an estimate to offer).
const showNutritionTab = computed(() => {
  const nutrition = recipe.value.nutrition || {};
  const hasValues = !!recipe.value.settings?.showNutrition
    && Object.values(nutrition).some(v => v !== null && v !== undefined && String(v).trim() !== "");
  return hasValues || (isOwnGroup.value && recipe.value.recipeIngredient.length > 0);
});

const tabs = computed(() => {
  const list: { key: RecipeTab; label: string }[] = [
    { key: "ingredients", label: i18n.t("recipe.ingredients") },
    { key: "steps", label: "Steps" },
  ];
  if (showNutritionTab.value) {
    list.push({ key: "nutrition", label: i18n.t("recipe.nutrition") });
  }
  return list;
});

watch(showNutritionTab, (show) => {
  if (!show && activeTab.value === "nutrition") {
    activeTab.value = "ingredients";
  }
});

/** =============================================================
 * RecipeChip Clicked
 */

function chipClicked(item: RecipeTag | RecipeCategory | RecipeTool, itemType: string) {
  if (!item.id) {
    return;
  }
  router.push(`/g/${groupSlug.value}?${itemType}=${item.id}`);
}

const scale = ref(1);

// expose to template
// (all variables used in template are top-level in <script setup>)
</script>

<style scoped>
.recipe-seg {
  position: relative;
  display: flex;
  margin: 16px 0 12px;
  padding: 4px;
  border-radius: 20px;
  background: rgba(var(--v-theme-on-surface), 0.07);
}

.recipe-seg__pill {
  position: absolute;
  top: 0;
  left: 0;
  border-radius: 16px;
  background: rgba(var(--v-theme-on-surface), 0.14);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.18);
  pointer-events: none;
  transition:
    transform 0.38s cubic-bezier(0.3, 1.2, 0.4, 1),
    width 0.38s cubic-bezier(0.3, 1.2, 0.4, 1),
    opacity 0.2s ease;
}

.recipe-seg__tab {
  position: relative;
  z-index: 1;
  flex: 1;
  min-width: 0;
  padding: 8px 4px;
  border: none;
  border-radius: 16px;
  background: transparent;
  font: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  color: rgba(var(--v-theme-on-surface), 0.6);
  cursor: pointer;
  transition: color 0.25s ease;
  -webkit-tap-highlight-color: transparent;
}

.recipe-seg__tab--on {
  color: rgb(var(--v-theme-on-surface));
}

/* Only the arriving section animates; the old one leaves at once so the page doesn't jump. */
.recipe-seg-next-enter-active,
.recipe-seg-prev-enter-active {
  transition:
    opacity 0.26s ease,
    transform 0.32s cubic-bezier(0.22, 0.9, 0.3, 1);
}
.recipe-seg-next-leave-active,
.recipe-seg-prev-leave-active {
  display: none;
}
.recipe-seg-next-enter-from {
  opacity: 0;
  transform: translateX(24px);
}
.recipe-seg-prev-enter-from {
  opacity: 0;
  transform: translateX(-24px);
}

@media (prefers-reduced-motion: reduce) {
  .recipe-seg__pill,
  .recipe-seg-next-enter-active,
  .recipe-seg-prev-enter-active {
    transition: none;
  }
}

.recipe-seg__tab:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: -2px;
}
</style>

<style lang="css">
.flip-list-move {
  transition: transform 0.5s;
}

.no-move {
  transition: transform 0s;
}

.ghost {
  opacity: 0.5;
}

.list-group {
  min-height: 38px;
}

.list-group-item i {
  cursor: pointer;
}
</style>
