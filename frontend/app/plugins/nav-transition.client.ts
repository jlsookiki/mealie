import { navDirection } from "~/lib/navigation/nav-direction";

// Pick the page animation (assets/transitions.css) for each navigation. Runs in
// beforeResolve, after every beforeEach, so the recipe sheet has already marked
// its own navigations, which animate the sheet instead of the page.
export default defineNuxtPlugin(() => {
  useRouter().beforeResolve((to, from) => {
    if (to.meta.pageTransition === false) {
      return;
    }
    to.meta.pageTransition = { name: `nav-${navDirection(from.fullPath, to.fullPath)}`, mode: "out-in" };
  });
});
