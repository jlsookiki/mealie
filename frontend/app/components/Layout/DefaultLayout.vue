<template>
  <v-app
    dark
    :class="{ 'app--phone': phoneChrome, 'app--sheet-open': sheetOpen }"
  >
    <TheSnackbar />

    <AppHeader :floating="phoneChrome" />

    <AppSidebar
      v-if="!phoneChrome"
      v-model="sidebar"
      :permanent="lgAndUp"
      :top-link="topLinks"
      :secondary-links="cookbookLinks || []"
    >
      <v-btn
        v-if="isOwnGroup"
        rounded
        size="large"
        class="ml-2 mt-3"
        variant="elevated"
        elevation="2"
        :color="$vuetify.theme.current.dark ? 'background-lighten-1' : 'background-darken-1'"
        @click="quickAdd = true"
      >
        <v-icon
          start
          size="large"
          color="primary"
        >
          {{ $globals.icons.createAlt }}
        </v-icon>
        {{ $t("general.create") }}
      </v-btn>
    </AppSidebar>

    <RecipeQuickAddDialog
      v-model="quickAdd"
      :as-sheet="phoneChrome"
    />

    <template v-if="phoneChrome">
      <AppBottomNav
        :links="bottomNavLinks"
        :show-add="isOwnGroup"
        :more-open="moreSheet"
        @more="moreSheet = !moreSheet"
        @add="openQuickAdd"
      />
      <AppMoreSheet
        v-model="moreSheet"
        :links="topLinks"
        :secondary-links="cookbookLinks || []"
        :docked="bottomNavLinks"
      />
    </template>

    <v-main :class="phoneChrome ? 'app-main--phone' : 'pt-12'">
      <div
        ref="pageEl"
        class="app-page"
        :style="behindStyle"
      >
        <v-scroll-x-transition>
          <div>
            <!-- While a recipe sheet is open, keep rendering the page underneath it -->
            <NuxtPage :route="recipeSheet?.background" />
          </div>
        </v-scroll-x-transition>
      </div>
    </v-main>

    <AppRecipeSheet />
  </v-app>
</template>

<script setup lang="ts">
import { useLoggedInState } from "~/composables/use-logged-in-state";
import type { SideBarLink } from "~/types/application-types";
import { useCookbookPreferences } from "~/composables/use-users/preferences";
import { useCookbookStore, usePublicCookbookStore } from "~/composables/store/use-cookbook-store";
import type { ReadCookBook } from "~/lib/api/types/cookbook";
import AppMoreSheet from "~/components/Layout/LayoutParts/AppMoreSheet.vue";
import AppRecipeSheet from "~/components/Layout/LayoutParts/AppRecipeSheet.vue";
import { useRecipeSheet } from "~/composables/use-recipe-sheet";

const i18n = useI18n();
const { $globals } = useNuxtApp();
const display = useDisplay();
const lgAndUp = display.lgAndUp;
// Phones and tablets get the floating capsule, the dock and sheets; desktop keeps the sidebar.
const phoneChrome = computed(() => !lgAndUp.value);
const auth = useMealieAuth();
const { isOwnGroup } = useLoggedInState();

const route = useRoute();
const groupSlug = computed(() => route.params.groupSlug as string || auth.user.value?.groupSlug || "");

const quickAdd = ref(false);
const moreSheet = ref(false);

function openQuickAdd() {
  moreSheet.value = false;
  quickAdd.value = true;
}

// Close the More sheet whenever the page changes underneath it.
watch(() => route.fullPath, () => {
  moreSheet.value = false;
});

const { sheet: recipeSheet, isOpen: sheetOpen } = useRecipeSheet();

/*
  The page under a recipe sheet shrinks back slightly, like a card behind a card.
  It's clipped to what was on screen, around the middle of the viewport.
*/
const pageEl = ref<HTMLElement>();
const behindGeometry = ref<{ originY: number; top: number; bottom: number } | null>(null);
watch(sheetOpen, (open) => {
  const el = pageEl.value;
  if (!open || !el) {
    behindGeometry.value = null;
    return;
  }
  const rect = el.getBoundingClientRect();
  const viewport = window.innerHeight;
  behindGeometry.value = {
    originY: viewport / 2 - rect.top,
    top: Math.max(0, -rect.top),
    bottom: Math.max(0, rect.bottom - viewport),
  };
}, { flush: "pre" });

const behindStyle = computed(() => {
  const g = behindGeometry.value;
  if (!g) {
    return undefined;
  }
  return {
    transformOrigin: `50% ${g.originY}px`,
    clipPath: `inset(${g.top}px 0 ${g.bottom}px round 38px)`,
  };
});

const cookbookPreferences = useCookbookPreferences();
const ownCookbookStore = computed(() => isOwnGroup.value ? useCookbookStore(i18n) : null);
const publicCookbookStoreCache = ref<Record<string, ReturnType<typeof usePublicCookbookStore>>>({});

function getPublicCookbookStore(slug: string) {
  if (!publicCookbookStoreCache.value[slug]) {
    publicCookbookStoreCache.value[slug] = usePublicCookbookStore(slug, i18n);
  }
  return publicCookbookStoreCache.value[slug];
}

const cookbooks = computed(() => {
  if (ownCookbookStore.value) {
    return ownCookbookStore.value.store.value;
  }
  else if (groupSlug.value) {
    const publicStore = getPublicCookbookStore(groupSlug.value);
    return unref(publicStore.store);
  }
  return [];
});

const sidebar = ref<boolean>(false);
onMounted(() => {
  sidebar.value = display.lgAndUp.value;
});
watch(lgAndUp, (desktop) => {
  sidebar.value = desktop;
});

function cookbookAsLink(cookbook: ReadCookBook): SideBarLink {
  return {
    key: cookbook.slug || "",
    icon: $globals.icons.pages,
    title: cookbook.name,
    to: `/g/${groupSlug.value}/cookbooks/${cookbook.slug || ""}`,
    restricted: false,
  };
}

const currentUserHouseholdId = computed(() => auth.user.value?.householdId);
const cookbookLinks = computed<SideBarLink[]>(() => {
  if (!cookbooks.value?.length) {
    return [];
  }

  const sortedCookbooks = [...cookbooks.value].sort((a, b) => (a.position || 0) - (b.position || 0));

  const ownLinks: SideBarLink[] = [];
  const links: SideBarLink[] = [];
  const cookbooksByHousehold = sortedCookbooks.reduce((acc, cookbook) => {
    const householdName = cookbook.household?.name || "";
    (acc[householdName] ||= []).push(cookbook);
    return acc;
  }, {} as Record<string, ReadCookBook[]>);

  Object.entries(cookbooksByHousehold).forEach(([householdName, cookbooks]) => {
    if (!cookbooks.length) {
      return;
    }
    if (cookbooks[0].householdId === currentUserHouseholdId.value) {
      ownLinks.push(...cookbooks.map(cookbookAsLink));
    }
    else {
      links.push({
        key: householdName,
        icon: $globals.icons.book,
        title: householdName,
        children: cookbooks.map(cookbookAsLink),
        restricted: false,
      });
    }
  });

  links.sort((a, b) => a.title.localeCompare(b.title));
  if (auth.user.value && cookbookPreferences.value.hideOtherHouseholds) {
    return ownLinks;
  }
  else {
    return [...ownLinks, ...links];
  }
});

// Primary destinations for the mobile bottom nav (excludes nested/grouped links).
const bottomNavLinks = computed<SideBarLink[]>(() =>
  topLinks.value
    .filter(link => link.to && (!link.restricted || isOwnGroup.value))
    .slice(0, 4),
);

const topLinks = computed<SideBarLink[]>(() => [
  {
    icon: $globals.icons.silverwareForkKnife,
    to: `/g/${groupSlug.value}`,
    title: i18n.t("general.recipes"),
    tabIcon: "recipes",
    restricted: false,
  },
  {
    icon: $globals.icons.search,
    to: `/g/${groupSlug.value}/recipes/finder`,
    title: i18n.t("recipe-finder.recipe-finder"),
    shortTitle: "Finder",
    tabIcon: "finder",
    restricted: false,
  },
  {
    icon: $globals.icons.calendarMultiselect,
    title: i18n.t("meal-plan.meal-planner"),
    shortTitle: "Meal Plan",
    tabIcon: "mealplan",
    to: "/household/mealplan/planner/view",
    restricted: true,
  },
  {
    icon: $globals.icons.formatListCheck,
    title: i18n.t("shopping-list.shopping-lists"),
    shortTitle: "Shopping",
    tabIcon: "shopping",
    to: "/shopping-lists",
    restricted: true,
  },
  {
    icon: $globals.icons.timelineText,
    title: i18n.t("recipe.timeline"),
    to: `/g/${groupSlug.value}/recipes/timeline`,
    restricted: true,
  },
  {
    icon: $globals.icons.book,
    to: `/g/${groupSlug.value}/cookbooks`,
    title: i18n.t("cookbook.cookbooks"),
    restricted: true,
  },
  {
    icon: $globals.icons.organizers,
    title: i18n.t("general.organizers"),
    restricted: true,
    children: [
      {
        icon: $globals.icons.categories,
        to: `/g/${groupSlug.value}/recipes/categories`,
        title: i18n.t("sidebar.categories"),
        restricted: true,
      },
      {
        icon: $globals.icons.tags,
        to: `/g/${groupSlug.value}/recipes/tags`,
        title: i18n.t("sidebar.tags"),
        restricted: true,
      },
      {
        icon: $globals.icons.potSteam,
        to: `/g/${groupSlug.value}/recipes/tools`,
        title: i18n.t("tool.tools"),
        restricted: true,
      },
    ],
  },
]);
</script>

<style scoped>
/* The page pads itself clear of the capsule above and the dock below. */
.app-main--phone {
  padding-top: calc(env(safe-area-inset-top) + 12px + 56px + 8px) !important;
  padding-bottom: calc(var(--app-dock-clearance) + 12px) !important;
}

.app-page {
  transition:
    transform 0.38s cubic-bezier(0.2, 0.9, 0.3, 1),
    filter 0.38s ease;
}

.app--sheet-open .app-page {
  transform: scale(0.93) translateY(-8px);
  filter: brightness(0.72);
}

.app--sheet-open :deep(.app-capsule),
.app--sheet-open :deep(.app-dock) {
  opacity: 0;
  pointer-events: none;
}

.app--sheet-open :deep(.app-dock > *) {
  pointer-events: none;
}

@media (prefers-reduced-motion: reduce) {
  .app-page {
    transition: none;
  }
}
</style>
