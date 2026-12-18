import { installRecipeSheet } from "~/composables/use-recipe-sheet";

export default defineNuxtPlugin(() => {
  installRecipeSheet(useRouter());
});
