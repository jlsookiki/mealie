/** Share links made from the share sheet stay valid for this long: in practice, for good. */
export const SHARE_LINK_YEARS = 100;

/** A link this close to expiring is replaced rather than handed out again. */
const MIN_REMAINING_MS = 365 * 24 * 60 * 60 * 1000;

interface ShareTokenLike {
  id: string;
  expiresAt?: string | null;
}

/**
 * The link to hand out: the one that lasts longest, as long as it still has a
 * year left. Undefined means a fresh long-lived link should be made.
 */
export function pickShareToken<T extends ShareTokenLike>(tokens: T[], now = Date.now()): T | undefined {
  let best: T | undefined;
  let bestExpiry = -Infinity;
  for (const token of tokens) {
    const expiry = token.expiresAt ? Date.parse(token.expiresAt) : Number.NaN;
    if (Number.isFinite(expiry) && expiry > bestExpiry) {
      best = token;
      bestExpiry = expiry;
    }
  }
  return best && bestExpiry - now >= MIN_REMAINING_MS ? best : undefined;
}

/** True for links made by the share sheet, which are meant never to expire. */
export function isLongLived(token: { expiresAt?: string | null }, now = new Date()): boolean {
  if (!token.expiresAt) {
    return false;
  }
  return new Date(token.expiresAt).getFullYear() - now.getFullYear() >= SHARE_LINK_YEARS - 1;
}

export function longLivedExpiry(now = new Date()): Date {
  const expiry = new Date(now);
  expiry.setFullYear(expiry.getFullYear() + SHARE_LINK_YEARS);
  return expiry;
}

export function shareCardUrl(tokenId: string): string {
  return `/api/fork/share/${tokenId}/card.jpg`;
}
