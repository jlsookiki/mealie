import type { RouteLocationNormalizedLoaded, Router } from "vue-router";

/**
 * Recipe sheets: on a phone, tapping a recipe in a list opens it as a sheet over
 * that list instead of replacing it.
 *
 * The sheet is a real navigation to the recipe URL. The history entry carries a
 * marker naming the list underneath (its "background"); while that marker is on
 * the current entry, the layout keeps rendering the background page and shows
 * the recipe page in a sheet on top. Back (or closing the sheet) pops the entry,
 * so the list was never unmounted and keeps its scroll position.
 *
 * The marker includes an id that changes on every page load, so reloading or
 * opening a sheet URL directly renders the ordinary full recipe page.
 */

const STATE_KEY = "recipeSheet";
const SESSION = Math.random().toString(36).slice(2);
const RECIPE_PATH = /^\/g\/[^/]+\/r\/(?!create(?:\/|$))[^/]+\/?$/;
const PHONE_QUERY = "(max-width: 959.98px)";

interface SheetMarker {
  session: string;
  background: string;
  sheet: string;
}

interface RecipeSheetState {
  /** The page under the sheet, still mounted and rendered as it was. */
  background: RouteLocationNormalizedLoaded;
  /** The recipe route shown in the sheet. */
  route: RouteLocationNormalizedLoaded;
}

const sheet = shallowRef<RecipeSheetState | null>(null);
let opening = false;

export function isRecipePath(path: string) {
  return RECIPE_PATH.test(path);
}

function currentMarker(): SheetMarker | null {
  const marker = window.history.state?.[STATE_KEY] as SheetMarker | null | undefined;
  return marker && marker.session === SESSION ? marker : null;
}

/** Open a recipe as a sheet over the current page. */
export function openRecipeSheet(router: Router, to: string) {
  const target = router.resolve(to);
  const background = router.currentRoute.value;
  const marker: SheetMarker = { session: SESSION, background: background.fullPath, sheet: target.fullPath };
  opening = true;
  return router
    .push({ path: target.path, query: target.query, hash: target.hash, state: { [STATE_KEY]: { ...marker } } })
    .finally(() => {
      opening = false;
    });
}

/** The open sheet, if any: what it shows and what it covers. */
export const recipeSheetState = readonly(sheet);

export function useRecipeSheet() {
  const router = useRouter();

  return {
    sheet: recipeSheetState,
    isOpen: computed(() => !!sheet.value),
    open: (to: string) => openRecipeSheet(router, to),
    /** Close the sheet by stepping back to the page underneath it. */
    close: () => {
      if (sheet.value) {
        router.back();
      }
    },
  };
}

/**
 * Wire the sheet into the router and into link clicks. Called once from a
 * client plugin.
 */
export function installRecipeSheet(router: Router) {
  // Sheet navigations should neither scroll the page underneath nor run the
  // page cross-fade, which would fight the sheet's own animation.
  router.beforeEach((to) => {
    const marker = currentMarker();
    const isSheetNavigation
      = opening
        || (!!sheet.value && to.fullPath === sheet.value.background.fullPath)
        || (!!sheet.value && to.path === sheet.value.route.path)
        || (!!marker && marker.sheet === to.fullPath && isRecipePath(to.path));
    if (isSheetNavigation) {
      to.meta.pageTransition = false;
      to.meta.scrollToTop = false;
    }
  });

  router.afterEach((to, from, failure) => {
    if (failure) {
      return;
    }
    const marker = currentMarker();
    if (!marker || !isRecipePath(to.path)) {
      sheet.value = null;
    }
    else if (sheet.value && marker.background === sheet.value.background.fullPath) {
      // A replace inside the open sheet (e.g. the editor dropping ?edit=true).
      sheet.value = { background: sheet.value.background, route: to };
    }
    else if (marker.background === from.fullPath) {
      // Opened from the list, or stepped forward into a sheet entry again.
      sheet.value = { background: from, route: to };
    }
    else {
      sheet.value = null;
    }
  });

  const phone = window.matchMedia(PHONE_QUERY);
  const base = router.options.history.base.replace(/\/$/, "");

  // Intercept taps on recipe links in lists. Links stay real anchors, so long
  // press, new-tab and desktop clicks behave as before.
  document.addEventListener(
    "click",
    (e) => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !phone.matches) {
        return;
      }
      const target = e.target as Element | null;
      const anchor = target?.closest?.("a[href]") as HTMLAnchorElement | null;
      if (!anchor || (anchor.target && anchor.target !== "_self") || anchor.hasAttribute("download")) {
        return;
      }
      // Dialogs, menus and controls nested in a card keep their own behaviour.
      if (anchor.closest(".v-overlay, [data-no-recipe-sheet]")) {
        return;
      }
      const control = target?.closest("button, input, textarea, select, label, [role='button'], [role='menuitem']");
      if (control && control !== anchor && anchor.contains(control)) {
        return;
      }

      const url = new URL(anchor.href, window.location.href);
      if (url.origin !== window.location.origin) {
        return;
      }
      const path = base && url.pathname.startsWith(base) ? url.pathname.slice(base.length) || "/" : url.pathname;
      if (!isRecipePath(path)) {
        return;
      }

      const current = router.currentRoute.value;
      const layout = (current.meta.layout as string | undefined) ?? "default";
      if (sheet.value || isRecipePath(current.path) || layout !== "default") {
        return;
      }

      e.preventDefault();
      e.stopPropagation();
      openRecipeSheet(router, path + url.search + url.hash);
    },
    true,
  );
}
