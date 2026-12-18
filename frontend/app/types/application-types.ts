export interface SideBarLink {
  key?: string;
  icon: string;
  to?: string;
  href?: string;
  title: string;
  /** Label for the phone bottom bar, where the full title would wrap. */
  shortTitle?: string;
  children?: SideBarLink[];
  childrenStartExpanded?: boolean;
  restricted: boolean;
}

export type SidebarLinks = Array<SideBarLink>;
