/** Custom glyphs drawn for the phone dock; other links use their mdi icon. */
export type TabIconName = "recipes" | "finder" | "mealplan" | "shopping" | "more";

export interface SideBarLink {
  key?: string;
  icon: string;
  to?: string;
  href?: string;
  title: string;
  /** Label for the phone bottom bar, where the full title would wrap. */
  shortTitle?: string;
  /** Glyph for the phone dock. */
  tabIcon?: TabIconName;
  children?: SideBarLink[];
  childrenStartExpanded?: boolean;
  restricted: boolean;
}

export type SidebarLinks = Array<SideBarLink>;
