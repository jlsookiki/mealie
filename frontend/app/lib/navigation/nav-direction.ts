export type NavDirection = "forward" | "back" | "tab" | "fade";

// The bottom-bar destinations. Moving between two of them is a tab switch, not a drill-in.
const TAB_ROOTS = [
  /^\/g\/[^/]+$/,
  /^\/g\/[^/]+\/recipes\/finder$/,
  /^\/household\/mealplan\/planner(?:\/[^/]+)?$/,
  /^\/shopping-lists$/,
];

function clean(path: string) {
  return path.replace(/[?#].*$/, "").replace(/\/+$/, "") || "/";
}

export function isTabRoot(path: string) {
  const p = clean(path);
  return TAB_ROOTS.some(re => re.test(p));
}

function depth(path: string) {
  return clean(path).split("/").filter(Boolean).length;
}

/** Which way a page change should move: deeper slides in, shallower slides back, tabs cross-fade. */
export function navDirection(from: string, to: string): NavDirection {
  if (clean(from) === clean(to)) {
    return "fade";
  }
  if (isTabRoot(from) && isTabRoot(to)) {
    return "tab";
  }
  if (isTabRoot(to)) {
    return "back";
  }
  const d = depth(to) - depth(from);
  if (d > 0 || isTabRoot(from)) {
    return "forward";
  }
  if (d < 0) {
    return "back";
  }
  return "fade";
}
