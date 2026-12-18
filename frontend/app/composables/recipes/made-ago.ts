import { formatDistanceToNowStrict, isToday } from "date-fns";

/**
 * "Made today" / "Made 4 months ago" for a recipe's last-made date, or null
 * when it has never been made.
 */
export function madeAgo(lastMade: string | null | undefined, now: Date = new Date()): string | null {
  if (!lastMade) {
    return null;
  }
  // "Made it" entries are stamped at 23:59:59 local, so today's can sit in the future.
  const date = new Date(lastMade);
  if (Number.isNaN(date.getTime())) {
    return null;
  }
  if (isToday(date) || date > now) {
    return "Made today";
  }
  return `Made ${formatDistanceToNowStrict(date, { addSuffix: true })}`;
}
