import type { CSSProperties, Ref } from "vue";

/**
 * Position a single highlight pill under whichever child of `container` matches
 * `activeSelector`, so switching options slides it across instead of jumping.
 * `trigger` is whatever changes when the active option changes.
 */
export function useSlidingIndicator(container: Ref<HTMLElement | null>, activeSelector: string, trigger: () => unknown) {
  const box = ref<{ x: number; y: number; w: number; h: number } | null>(null);
  // No slide on first paint or after a resize: only when the user switches.
  const animate = ref(false);

  function measure() {
    const root = container.value;
    const el = root?.querySelector<HTMLElement>(activeSelector);
    if (!root || !el) {
      box.value = null;
      return;
    }
    box.value = { x: el.offsetLeft, y: el.offsetTop, w: el.offsetWidth, h: el.offsetHeight };
  }

  // The container can appear later (e.g. behind a v-if), so follow the ref.
  let observer: ResizeObserver | undefined;
  watch(container, (el) => {
    observer?.disconnect();
    animate.value = false;
    nextTick(measure);
    if (el && typeof ResizeObserver !== "undefined") {
      observer = new ResizeObserver(() => {
        animate.value = false;
        measure();
      });
      observer.observe(el);
    }
  }, { immediate: true, flush: "post" });
  onBeforeUnmount(() => observer?.disconnect());

  watch(trigger, () => {
    animate.value = !!box.value;
    nextTick(measure);
  });

  const style = computed<CSSProperties>(() => {
    const b = box.value;
    if (!b) {
      return { opacity: 0, transition: animate.value ? undefined : "none" };
    }
    return {
      opacity: 1,
      width: `${b.w}px`,
      height: `${b.h}px`,
      transform: `translate(${b.x}px, ${b.y}px)`,
      transition: animate.value ? undefined : "none",
    };
  });

  return { style, measure };
}
