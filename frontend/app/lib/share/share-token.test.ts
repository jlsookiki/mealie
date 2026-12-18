import { describe, expect, it } from "vitest";
import { isLongLived, longLivedExpiry, pickShareToken } from "./share-token";

const now = Date.parse("2026-12-18T00:00:00Z");
const inDays = (days: number) => new Date(now + days * 86_400_000).toISOString();

describe("pickShareToken", () => {
  it("hands out the longest-lived link", () => {
    const tokens = [
      { id: "a", expiresAt: inDays(800) },
      { id: "b", expiresAt: inDays(36_500) },
      { id: "c", expiresAt: inDays(400) },
    ];
    expect(pickShareToken(tokens, now)?.id).toBe("b");
  });

  it("makes a fresh link when the best one has under a year left", () => {
    expect(pickShareToken([{ id: "a", expiresAt: inDays(30) }], now)).toBeUndefined();
    expect(pickShareToken([{ id: "a", expiresAt: inDays(-1) }], now)).toBeUndefined();
  });

  it("makes a fresh link when there are none or none have a date", () => {
    expect(pickShareToken([], now)).toBeUndefined();
    expect(pickShareToken([{ id: "a", expiresAt: null }], now)).toBeUndefined();
  });
});

describe("longLivedExpiry", () => {
  it("is a century out", () => {
    expect(longLivedExpiry(new Date(now)).getUTCFullYear()).toBe(2126);
  });
});

describe("isLongLived", () => {
  const now = new Date("2026-12-18T00:00:00Z");

  it("recognises links the share sheet made", () => {
    expect(isLongLived({ expiresAt: longLivedExpiry(now).toISOString() }, now)).toBe(true);
  });

  it("leaves dated links alone", () => {
    expect(isLongLived({ expiresAt: "2027-01-17T00:00:00Z" }, now)).toBe(false);
    expect(isLongLived({ expiresAt: null }, now)).toBe(false);
  });
});
