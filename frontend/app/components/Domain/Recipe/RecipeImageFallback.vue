<template>
  <div
    class="recipe-fallback"
    :style="fallbackStyle"
    role="img"
    :aria-label="name"
  >
    <span
      class="recipe-fallback__monogram"
      aria-hidden="true"
    >{{ initials }}</span>
    <slot />
  </div>
</template>

<script setup lang="ts">
interface Props {
  name?: string | null;
  /** Stable key for the colour choice; the slug or id, so renames don't recolour. */
  seed?: string | null;
  height?: number | string;
}
const props = withDefaults(defineProps<Props>(), {
  name: "",
  seed: "",
  height: "100%",
});

// Warm, food-toned pairs that sit inside the theme's terracotta/sage palette.
const PALETTES: [string, string][] = [
  ["#D9825F", "#A9472E"], // terracotta
  ["#E0A64E", "#B0702A"], // saffron
  ["#8E9C74", "#56633F"], // sage
  ["#5E918A", "#335A55"], // herb
  ["#CC7A6B", "#94473D"], // rose clay
  ["#B49A5A", "#7A6630"], // mustard
  ["#C98F6B", "#8A5638"], // cinnamon
];

const SKIP_WORDS = new Set(["a", "an", "and", "the", "with", "of", "&", "+", "in", "on"]);

function hash(text: string) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

const initials = computed(() => {
  const words = (props.name || "")
    .split(/[\s\-–—/]+/)
    .map(w => w.replace(/[^\p{L}\p{N}]/gu, ""))
    .filter(w => w && !SKIP_WORDS.has(w.toLowerCase()));
  return words
    .slice(0, 2)
    .map(w => w.charAt(0).toUpperCase())
    .join("");
});

const fallbackStyle = computed(() => {
  const h = hash(props.seed || props.name || "");
  const [light, deep] = PALETTES[h % PALETTES.length];
  const angle = 120 + (h >> 4) % 50;
  return {
    "height": typeof props.height === "number" ? `${props.height}px` : props.height,
    "--fallback-light": light,
    "--fallback-deep": deep,
    "--fallback-angle": `${angle}deg`,
  };
});
</script>

<style scoped>
.recipe-fallback {
  position: relative;
  width: 100%;
  min-height: 100%;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  container-type: size;
  background:
    radial-gradient(120% 90% at 18% 12%, rgba(255, 246, 236, 0.28), transparent 55%),
    radial-gradient(rgba(255, 246, 236, 0.07) 1px, transparent 1.2px) 0 0 / 7px 7px,
    linear-gradient(var(--fallback-angle), var(--fallback-light), var(--fallback-deep));
}

.recipe-fallback__monogram {
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 3rem;
  font-size: clamp(1rem, 38cqmin, 9rem);
  line-height: 1;
  letter-spacing: -0.02em;
  color: rgba(255, 246, 236, 0.92);
  text-shadow: 0 2px 12px rgba(43, 37, 33, 0.18);
  user-select: none;
}
</style>
