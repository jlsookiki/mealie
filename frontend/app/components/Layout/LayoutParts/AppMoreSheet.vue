<template>
  <div>
    <AnnouncementDialog v-model="showAnnouncements" />
    <LanguageDialog v-model="languageDialog" />

    <AppGlassSheet
      v-model="open"
      title="More"
    >
      <NuxtLink
        v-if="loggedIn && sessionUser"
        to="/user/profile"
        class="more-sheet__user more-sheet__tile"
        @click="open = false"
      >
        <UserAvatar
          :user-id="sessionUser.id"
          :tooltip="false"
          size="36"
        />
        <span class="more-sheet__user-name">{{ sessionUser.fullName }}</span>
      </NuxtLink>

      <div
        v-if="pageTiles.length"
        class="more-sheet__grid"
      >
        <component
          :is="tile.to ? NuxtLink : 'button'"
          v-for="tile in pageTiles"
          :key="tile.key"
          :to="tile.to"
          :type="tile.to ? undefined : 'button'"
          class="more-sheet__tile"
          @click="onTile(tile)"
        >
          <v-icon
            size="22"
            :icon="tile.icon"
          />
          <span class="more-sheet__label">{{ tile.title }}</span>
        </component>
      </div>

      <template v-if="cookbookTiles.length">
        <p class="more-sheet__section">
          {{ $t("cookbook.cookbooks") }}
        </p>
        <div class="more-sheet__grid">
          <NuxtLink
            v-for="tile in cookbookTiles"
            :key="tile.key"
            :to="tile.to"
            class="more-sheet__tile"
            @click="open = false"
          >
            <v-icon
              size="22"
              :icon="tile.icon"
            />
            <span class="more-sheet__label">{{ tile.title }}</span>
          </NuxtLink>
        </div>
      </template>

      <p class="more-sheet__section">
        {{ $t("general.settings") }}
      </p>
      <div class="more-sheet__grid">
        <component
          :is="tile.to ? NuxtLink : 'button'"
          v-for="tile in accountTiles"
          :key="tile.key"
          :to="tile.to"
          :type="tile.to ? undefined : 'button'"
          class="more-sheet__tile"
          @click="onTile(tile)"
        >
          <v-badge
            v-if="tile.badge"
            color="accent"
            :content="tile.badge"
            offset-x="-4"
            offset-y="-2"
          >
            <v-icon
              size="22"
              :icon="tile.icon"
            />
          </v-badge>
          <v-icon
            v-else
            size="22"
            :icon="tile.icon"
          />
          <span class="more-sheet__label">{{ tile.title }}</span>
        </component>
      </div>
    </AppGlassSheet>
  </div>
</template>

<script setup lang="ts">
import { NuxtLink } from "#components";
import AppGlassSheet from "./AppGlassSheet.vue";
import AnnouncementDialog from "~/components/Domain/Announcement/AnnouncementDialog.vue";
import UserAvatar from "~/components/Domain/User/UserAvatar.vue";
import { useLoggedInState } from "~/composables/use-logged-in-state";
import { useToggleDarkMode } from "~/composables/use-utils";
import { useAnnouncements } from "~/composables/use-announcements";
import type { SideBarLink, SidebarLinks } from "~/types/application-types";

interface Tile {
  key: string;
  title: string;
  icon: string;
  to?: string;
  badge?: number;
  action?: () => void;
}

const props = defineProps<{
  /** Every primary link; the ones already in the dock are left out. */
  links: SidebarLinks;
  /** Cookbook links, as the sidebar shows them. */
  secondaryLinks: SidebarLinks;
  /** Links shown in the dock. */
  docked: SidebarLinks;
}>();

const open = defineModel<boolean>({ default: false });

const i18n = useI18n();
const { $globals } = useNuxtApp();
const vuetifyTheme = useTheme();
const auth = useMealieAuth();
const sessionUser = computed(() => auth.user.value);
const { loggedIn, isOwnGroup } = useLoggedInState();
const toggleDark = useToggleDarkMode();
const { announcementsEnabled, newAnnouncements } = useAnnouncements();

const showAnnouncements = ref(false);
const languageDialog = ref(false);

function visible(link: SideBarLink) {
  return !link.restricted || isOwnGroup.value;
}

/** Flatten groups (e.g. Organizers) into their destinations. */
function flatten(links: SidebarLinks): SideBarLink[] {
  return links.filter(visible).flatMap(link => (link.children ? flatten(link.children) : link.to ? [link] : []));
}

function asTile(link: SideBarLink): Tile {
  return { key: link.key || link.to || link.title, title: link.title, icon: link.icon, to: link.to };
}

const dockedPaths = computed(() => new Set(props.docked.map(link => link.to)));
const pageTiles = computed(() => flatten(props.links).filter(link => !dockedPaths.value.has(link.to)).map(asTile));
const cookbookTiles = computed(() => flatten(props.secondaryLinks).map(asTile));

const accountTiles = computed<Tile[]>(() => {
  const tiles: Tile[] = [];
  if (loggedIn.value && isOwnGroup.value && sessionUser.value) {
    tiles.push({
      key: "favorites",
      title: i18n.t("user.favorite-recipes"),
      icon: $globals.icons.heart,
      to: `/user/${sessionUser.value.id}/favorites`,
    });
  }
  if (loggedIn.value && announcementsEnabled.value) {
    tiles.push({
      key: "announcements",
      title: i18n.t("announcements.announcements"),
      icon: $globals.icons.bullhornVariant,
      badge: newAnnouncements.value.length || undefined,
      action: () => (showAnnouncements.value = true),
    });
  }
  if (loggedIn.value) {
    tiles.push({ key: "settings", title: i18n.t("profile.user-settings"), icon: $globals.icons.cog, to: "/user/profile" });
  }
  if (sessionUser.value?.canManage) {
    tiles.push({ key: "data", title: i18n.t("data-pages.data-management"), icon: $globals.icons.manageData, to: "/group/data" });
  }
  if (sessionUser.value?.admin) {
    tiles.push({ key: "admin", title: i18n.t("settings.admin-settings"), icon: $globals.icons.wrench, to: "/admin/site-settings" });
  }
  tiles.push({
    key: "language",
    title: i18n.t("sidebar.language"),
    icon: $globals.icons.translate,
    action: () => (languageDialog.value = true),
  });
  const dark = vuetifyTheme.current.value.dark;
  tiles.push({
    key: "theme",
    title: dark ? i18n.t("settings.theme.light-mode") : i18n.t("settings.theme.dark-mode"),
    icon: dark ? $globals.icons.weatherSunny : $globals.icons.weatherNight,
    action: () => toggleDark(),
  });
  if (loggedIn.value) {
    tiles.push({ key: "logout", title: i18n.t("user.logout"), icon: $globals.icons.logout, action: logout });
  }
  else {
    tiles.push({ key: "login", title: i18n.t("user.login"), icon: $globals.icons.user, to: "/login" });
  }
  return tiles;
});

function onTile(tile: Tile) {
  if (tile.key !== "theme") {
    open.value = false;
  }
  tile.action?.();
}

async function logout() {
  try {
    await auth.signOut("/login?direct=1");
  }
  catch (e) {
    console.error(e);
  }
}
</script>

<style scoped>
.more-sheet__grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.more-sheet__tile {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
  min-height: 86px;
  padding: 14px;
  border-radius: 20px;
  font: inherit;
  font-size: 0.875rem;
  font-weight: 600;
  line-height: 1.25;
  text-align: start;
  text-decoration: none;
  color: inherit;
  cursor: pointer;
  background: rgba(255, 248, 240, 0.07);
  border: 1px solid rgba(255, 248, 240, 0.16);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22);
  transition:
    background-color 0.15s ease,
    transform 0.15s ease;
}

.v-theme--light .more-sheet__tile {
  background: rgba(255, 255, 255, 0.55);
  border-color: rgba(90, 70, 55, 0.12);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

.more-sheet__tile:active {
  transform: scale(0.97);
}

.more-sheet__tile:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: 2px;
}

.more-sheet__tile.router-link-exact-active {
  background: rgba(240, 149, 107, 0.16);
  color: #f0956b;
}

.more-sheet__label {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
}

.more-sheet__user {
  flex-direction: row;
  align-items: center;
  min-height: 0;
  margin-bottom: 10px;
  padding: 10px 14px;
}

.more-sheet__user-name {
  font-size: 1rem;
}

.more-sheet__section {
  margin: 16px 4px 8px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  opacity: 0.6;
}
</style>
