import { describe, expect, it } from "vitest";
import { navDirection } from "./nav-direction";

describe("navDirection", () => {
  it("cross-fades between bottom-bar tabs", () => {
    expect(navDirection("/g/home", "/shopping-lists")).toBe("tab");
    expect(navDirection("/g/home/recipes/finder", "/household/mealplan/planner/view")).toBe("tab");
  });

  it("slides forward when drilling in from a tab or deeper", () => {
    expect(navDirection("/g/home", "/g/home/r/beef-stew")).toBe("forward");
    expect(navDirection("/g/home", "/g/home/cookbooks/dinners")).toBe("forward");
    expect(navDirection("/shopping-lists", "/shopping-lists/abc")).toBe("forward");
  });

  it("slides back when returning to a tab or going shallower", () => {
    expect(navDirection("/g/home/r/beef-stew", "/g/home")).toBe("back");
    expect(navDirection("/g/home/cookbooks/dinners", "/g/home/cookbooks")).toBe("back");
  });

  it("ignores query strings and trailing slashes", () => {
    expect(navDirection("/g/home/", "/g/home?search=x")).toBe("fade");
    expect(navDirection("/g/home/r/a?edit=true", "/g/home/")).toBe("back");
  });

  it("fades between unrelated pages at the same depth", () => {
    expect(navDirection("/user/profile", "/group/data")).toBe("fade");
  });
});
