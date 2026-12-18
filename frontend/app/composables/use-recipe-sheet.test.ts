import { beforeAll, describe, expect, test, vi } from "vitest";
// vue-router comes with Nuxt; the test drives a real router outside the app.
// eslint-disable-next-line import/no-extraneous-dependencies
import { createRouter, createWebHistory } from "vue-router";
import type { Router } from "vue-router";
import { installRecipeSheet, isRecipePath, openRecipeSheet, recipeSheetState } from "./use-recipe-sheet";

const Blank = { render: () => null };

function afterNextNavigation(router: Router) {
  return new Promise<void>((resolve) => {
    const stop = router.afterEach(() => {
      stop();
      resolve();
    });
  });
}

describe("isRecipePath", () => {
  test("recipe pages", () => {
    expect(isRecipePath("/g/home/r/pasta")).toBe(true);
    expect(isRecipePath("/g/home/r/pasta/")).toBe(true);
  });
  test("not recipe pages", () => {
    expect(isRecipePath("/g/home")).toBe(false);
    expect(isRecipePath("/g/home/r/create")).toBe(false);
    expect(isRecipePath("/g/home/r/create/url")).toBe(false);
    expect(isRecipePath("/g/home/recipes/finder")).toBe(false);
    expect(isRecipePath("/g/home/r/pasta/extra")).toBe(false);
  });
});

describe("recipe sheet routing", () => {
  let router: Router;

  beforeAll(async () => {
    vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} }));
    router = createRouter({
      history: createWebHistory(),
      routes: [
        { path: "/g/:groupSlug", component: Blank },
        { path: "/g/:groupSlug/r/:slug", component: Blank },
      ],
    });
    installRecipeSheet(router);
    await router.push("/g/home?tags=1");
  });

  test("opening keeps the list underneath, without scrolling or a cross-fade", async () => {
    let meta: Record<string, unknown> = {};
    const stop = router.beforeResolve((to) => {
      meta = { ...to.meta };
    });
    await openRecipeSheet(router, "/g/home/r/pasta");
    stop();

    expect(router.currentRoute.value.fullPath).toBe("/g/home/r/pasta");
    expect(recipeSheetState.value?.background.fullPath).toBe("/g/home?tags=1");
    expect(recipeSheetState.value?.route.fullPath).toBe("/g/home/r/pasta");
    expect(meta.scrollToTop).toBe(false);
    expect(meta.viewTransition).toBe(false);
  });

  test("a query change inside the sheet keeps it open", async () => {
    await router.replace({ query: { edit: "true" } });
    expect(recipeSheetState.value?.route.fullPath).toBe("/g/home/r/pasta?edit=true");
    await router.replace({ query: {} });
  });

  test("back closes it and returns to the list", async () => {
    const done = afterNextNavigation(router);
    router.back();
    await done;
    expect(router.currentRoute.value.fullPath).toBe("/g/home?tags=1");
    expect(recipeSheetState.value).toBeNull();
  });

  test("forward reopens the same sheet", async () => {
    const done = afterNextNavigation(router);
    router.forward();
    await done;
    expect(recipeSheetState.value?.route.fullPath).toBe("/g/home/r/pasta");
    const back = afterNextNavigation(router);
    router.back();
    await back;
  });

  test("an ordinary link to a recipe is a full page", async () => {
    await router.push("/g/home/r/soup");
    expect(recipeSheetState.value).toBeNull();
  });

  test("a marker from an earlier page load (a reload) is a full page", async () => {
    await router.push("/g/home");
    await router.push({
      path: "/g/home/r/stew",
      state: { recipeSheet: { session: "earlier-load", background: "/g/home", sheet: "/g/home/r/stew" } },
    });
    expect(recipeSheetState.value).toBeNull();
  });
});
