import { navDirection } from "~/lib/navigation/nav-direction";

// Tell the page-change animation (assets/transitions.css) which way to move.
export default defineNuxtPlugin(() => {
  useRouter().beforeEach((to, from) => {
    document.documentElement.dataset.nav = navDirection(from.fullPath, to.fullPath);
  });
});
