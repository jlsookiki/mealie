import { describe, expect, it } from "vitest";
import { numericGroupSeparator } from "./numeric-group-separator";

describe("numericGroupSeparator", () => {
  it("uses the locale's grouping character", () => {
    expect(numericGroupSeparator("en-US")).toBe(",");
    expect(numericGroupSeparator("de-DE")).toBe(".");
  });

  it("falls back to a comma for an unknown locale tag", () => {
    expect(numericGroupSeparator("not a locale!")).toBe(",");
  });
});
