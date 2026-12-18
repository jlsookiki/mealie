<template>
  <div class="shelves">
    <header
      v-if="firstName"
      class="shelves__greeting"
    >
      <p class="shelves__eyebrow">
        {{ greeting }}, {{ firstName }}
      </p>
      <h1 class="shelves__headline">
        What are we cooking?
      </h1>
    </header>

    <RecipeShelfRow
      v-for="row in visibleRows"
      :key="row.key"
      :title="row.title"
      :subtitle="row.subtitle"
      :recipes="row.recipes"
      :loading="row.loading"
      :to="row.to"
      :meta="row.meta"
      :group-slug="groupSlug"
    />
  </div>
</template>

<script setup lang="ts">
import { formatDistanceToNowStrict, isToday } from "date-fns";
import RecipeShelfRow from "./RecipeShelfRow.vue";
import { useLazyRecipes } from "~/composables/recipes";
import { useLoggedInState } from "~/composables/use-logged-in-state";
import { useCookbookStore, usePublicCookbookStore } from "~/composables/store/use-cookbook-store";
import type { Recipe } from "~/lib/api/types/recipe";

interface ShelfRow {
  key: string;
  title: string;
  subtitle?: string;
  recipes: Recipe[];
  loading: boolean;
  to?: string;
  meta?: (recipe: Recipe) => string | null;
}

const ROW_SIZE = 12;

const auth = useMealieAuth();
const route = useRoute();
const { isOwnGroup } = useLoggedInState();
const groupSlug = computed(() => (route.params.groupSlug as string) || auth.user.value?.groupSlug || "");

const { fetchMore } = useLazyRecipes(isOwnGroup.value ? null : groupSlug.value);
const cookbookStore = isOwnGroup.value ? useCookbookStore() : usePublicCookbookStore(groupSlug.value);

const firstName = computed(() => (auth.user.value?.fullName || "").trim().split(/\s+/)[0] || "");
const greeting = computed(() => {
  const hour = new Date().getHours();
  if (hour < 5) return "Late night";
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
});

function madeAgo(recipe: Recipe) {
  if (!recipe.lastMade) {
    return null;
  }
  // "Made it" entries are stamped at 23:59:59 local, so today's can sit in the future.
  const date = new Date(recipe.lastMade);
  if (isToday(date) || date > new Date()) {
    return "Made today";
  }
  return `Made ${formatDistanceToNowStrict(date, { addSuffix: true })}`;
}

const recent = reactive<ShelfRow>({ key: "recent", title: "Recently added", recipes: [], loading: true });
const cookAgain = reactive<ShelfRow>({
  key: "cook-again",
  title: "Cook again",
  subtitle: "Things you've made lately",
  recipes: [],
  loading: true,
  meta: madeAgo,
});
const cookbookRows = ref<ShelfRow[]>([]);

const cookbooks = computed(() => {
  const all = [...(unref(cookbookStore.store) || [])];
  const householdId = auth.user.value?.householdId;
  const mine = isOwnGroup.value && householdId ? all.filter(c => c.householdId === householdId) : all;
  return mine.sort((a, b) => (a.position || 0) - (b.position || 0));
});

// Same order all day, a fresh mix tomorrow.
const dailySeed = new Date().toISOString().slice(0, 10);

async function loadCookbookRows() {
  const withSlugs = cookbooks.value.filter(c => c.slug);
  cookbookRows.value = withSlugs
    .map(c => reactive<ShelfRow>({
      key: `cookbook-${c.id}`,
      title: c.name,
      subtitle: c.description || "",
      recipes: [],
      loading: true,
      to: `/g/${groupSlug.value}/cookbooks/${c.slug}`,
    }));

  await Promise.all(cookbookRows.value.map(async (row, i) => {
    const slug = withSlugs[i]?.slug || "";
    row.recipes = await fetchMore(1, ROW_SIZE, "random", "desc", null, { cookbook: slug, _searchSeed: dailySeed });
    row.loading = false;
  }));
}

watch(
  () => cookbooks.value.map(c => c.id).join(","),
  () => loadCookbookRows(),
  { immediate: true },
);

onMounted(async () => {
  await Promise.all([
    (async () => {
      recent.recipes = await fetchMore(1, ROW_SIZE, "created_at", "desc");
      recent.loading = false;
    })(),
    (async () => {
      // Ordering by last_made uses this household's date; recipes never made sort last.
      const made = await fetchMore(1, ROW_SIZE + 4, "last_made", "desc", "last");
      cookAgain.recipes = made.filter(r => !!r.lastMade).slice(0, ROW_SIZE);
      cookAgain.loading = false;
    })(),
  ]);
});

const visibleRows = computed<ShelfRow[]>(() =>
  [recent, cookAgain, ...cookbookRows.value].filter(row => row.loading || row.recipes.length > 0),
);
</script>

<style scoped>
.shelves {
  padding-top: 8px;
}

.shelves__greeting {
  padding: 4px 16px 18px;
}

.shelves__eyebrow {
  margin: 0;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: rgb(var(--v-theme-primary));
}

.shelves__headline {
  margin: 2px 0 0;
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 600;
  line-height: 1.1;
  letter-spacing: -0.02em;
}

@media (min-width: 960px) {
  .shelves__greeting {
    padding-left: 24px;
    padding-right: 24px;
  }
  .shelves__headline {
    font-size: 2.5rem;
  }
}
</style>
