import type { InjectionKey } from "vue";

export interface RecipeSheetContext {
  /** Close the sheet and return to the list underneath. */
  close: () => void;
}

/** Provided by the recipe sheet to the recipe page rendered inside it. */
export const RecipeSheetKey: InjectionKey<RecipeSheetContext> = Symbol("RecipeSheet");
