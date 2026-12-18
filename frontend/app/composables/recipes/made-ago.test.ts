import { describe, expect, test, vi, afterEach } from "vitest";
import { madeAgo } from "./made-ago";

describe("madeAgo", () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  test("never made", () => {
    expect(madeAgo(null)).toBeNull();
    expect(madeAgo(undefined)).toBeNull();
    expect(madeAgo("")).toBeNull();
    expect(madeAgo("not a date")).toBeNull();
  });

  test("today, including entries stamped later today", () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date(2026, 11, 18, 9, 0, 0));
    expect(madeAgo(new Date(2026, 11, 18, 23, 59, 59).toISOString())).toBe("Made today");
  });

  test("months ago", () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date(2026, 11, 18, 9, 0, 0));
    expect(madeAgo(new Date(2026, 7, 10, 12, 0, 0).toISOString())).toBe("Made 4 months ago");
  });
});
