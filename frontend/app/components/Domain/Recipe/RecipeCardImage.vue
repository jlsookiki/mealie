<template>
  <v-img
    v-if="!fallBackImage"
    :height="height"
    cover
    min-height="125"
    max-height="fill-height"
    :src="getImage(recipeId)"
    @click="$emit('click')"
    @load="fallBackImage = false"
    @error="fallBackImage = true"
  >
    <slot />
  </v-img>
  <RecipeImageFallback
    v-else
    :name="name"
    :seed="slug || recipeId"
    :height="height"
    class="recipe-card-image__fallback"
    @click="$emit('click')"
  >
    <slot />
  </RecipeImageFallback>
</template>

<script setup lang="ts">
import RecipeImageFallback from "./RecipeImageFallback.vue";
import { useStaticRoutes } from "~/composables/api";

interface Props {
  tiny?: boolean | null;
  small?: boolean | null;
  large?: boolean | null;
  iconSize?: number | string;
  slug?: string | null;
  name?: string | null;
  recipeId: string;
  /** null or "" means the recipe has no image; undefined means unknown (try loading). */
  imageVersion?: string | null;
  height?: number | string;
}
const props = withDefaults(defineProps<Props>(), {
  tiny: null,
  small: null,
  large: null,
  iconSize: 100,
  slug: null,
  name: null,
  imageVersion: undefined,
  height: "100%",
});

defineEmits<{
  click: [];
}>();

const { recipeImage, recipeSmallImage, recipeTinyImage } = useStaticRoutes();

// Skip the 404 round-trip when the recipe is known to have no image.
const hasNoImage = () => props.imageVersion === null || props.imageVersion === "";
const fallBackImage = ref(hasNoImage());
const imageSize = computed(() => {
  if (props.tiny) return "tiny";
  if (props.small) return "small";
  if (props.large) return "large";
  return "large";
});

watch(
  () => [props.recipeId, props.imageVersion],
  () => {
    fallBackImage.value = hasNoImage();
  },
);

function getImage(recipeId: string) {
  switch (imageSize.value) {
    case "tiny":
      return recipeTinyImage(recipeId, props.imageVersion);
    case "small":
      return recipeSmallImage(recipeId, props.imageVersion);
    case "large":
      return recipeImage(recipeId, props.imageVersion);
  }
}
</script>

<style scoped>
.recipe-card-image__fallback > :deep(div) {
  top: 0;
  position: absolute;
  z-index: 1;
}
</style>
