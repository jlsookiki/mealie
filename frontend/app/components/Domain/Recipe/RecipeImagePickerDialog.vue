<template>
  <v-dialog
    v-model="open"
    max-width="760"
    :fullscreen="$vuetify.display.xs"
    scrollable
  >
    <v-card
      class="picker"
      :rounded="$vuetify.display.xs ? 0 : 'xl'"
    >
      <div class="picker__header">
        <div>
          <p class="picker__eyebrow">
            AI cover photo
          </p>
          <h2 class="picker__title">
            Pick a photo for {{ recipeName || "this recipe" }}
          </h2>
        </div>
        <v-spacer />
        <v-btn
          icon
          variant="text"
          aria-label="Close"
          @click="open = false"
        >
          <v-icon :icon="mdiClose" />
        </v-btn>
      </div>

      <v-card-text class="picker__body">
        <!-- Generating -->
        <div
          v-if="phase === 'generating'"
          class="picker__grid"
          aria-busy="true"
        >
          <div
            v-for="n in count"
            :key="n"
            class="picker__tile picker__tile--loading"
            :style="{ animationDelay: `${(n - 1) * 0.2}s` }"
          >
            <v-icon
              :icon="mdiCreation"
              class="picker__sparkle"
              :style="{ animationDelay: `${(n - 1) * 0.35}s` }"
            />
          </div>
        </div>
        <div
          v-if="phase === 'generating'"
          class="picker__status"
          aria-live="polite"
        >
          <span class="picker__status-line">{{ statusMessage }}</span>
          <span class="picker__status-time">{{ elapsedLabel }} · usually about a minute</span>
        </div>

        <!-- Error -->
        <v-alert
          v-else-if="phase === 'error'"
          type="error"
          variant="tonal"
          rounded="lg"
          class="mb-4"
        >
          {{ errorMessage }}
        </v-alert>

        <!-- Candidates -->
        <template v-if="phase === 'ready'">
          <p class="picker__hint">
            Tap a photo to use it as the cover.
          </p>
          <div class="picker__grid">
            <button
              v-for="(candidate, i) in candidates"
              :key="candidate.id"
              type="button"
              class="picker__tile picker__tile--option"
              :class="{ 'picker__tile--applying': applyingId === candidate.id }"
              :disabled="!!applyingId"
              :aria-label="`Use option ${i + 1}`"
              @click="apply(candidate)"
            >
              <img
                :src="candidate.dataUrl"
                :alt="`Option ${i + 1} for ${recipeName}`"
                class="picker__img"
              >
              <span class="picker__badge">
                <v-progress-circular
                  v-if="applyingId === candidate.id"
                  indeterminate
                  size="16"
                  width="2"
                />
                <v-icon
                  v-else
                  :icon="mdiCheck"
                  size="16"
                />
                {{ applyingId === candidate.id ? "Saving…" : "Use this" }}
              </span>
            </button>
          </div>
        </template>

        <v-expand-transition>
          <div
            v-if="phase !== 'generating'"
            class="picker__describe"
          >
            <v-textarea
              v-model="visual"
              label="What does it look like? (optional)"
              placeholder="e.g. golden crust, cut into squares, served on a wooden board"
              hint="Describing the finished dish gets much closer results than the name alone."
              persistent-hint
              variant="outlined"
              rounded="lg"
              rows="2"
              auto-grow
              density="comfortable"
            />
          </div>
        </v-expand-transition>
      </v-card-text>

      <v-card-actions class="picker__actions">
        <v-btn
          variant="text"
          @click="open = false"
        >
          Cancel
        </v-btn>
        <v-spacer />
        <v-btn
          color="primary"
          variant="flat"
          rounded="lg"
          :loading="phase === 'generating'"
          :disabled="!!applyingId"
          @click="generate"
        >
          <v-icon
            start
            :icon="phase === 'idle' ? mdiCreation : mdiRefresh"
          />
          {{ phase === "idle" ? "Generate options" : "Try again" }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup lang="ts">
import { mdiCheck, mdiClose, mdiCreation, mdiRefresh } from "@mdi/js";
import { useUserApi } from "~/composables/api";
import { alert } from "~/composables/use-toast";
import type { GeneratedImageCandidate } from "~/lib/api/user/recipes/recipe";

interface Props {
  slug: string;
  recipeName?: string;
  count?: number;
}
const props = withDefaults(defineProps<Props>(), {
  recipeName: "",
  count: 3,
});

const emit = defineEmits<{
  /** Fired with the new image version after a candidate is saved as the recipe image. */
  applied: [image: string];
}>();

const open = defineModel<boolean>({ default: false });

const api = useUserApi();

type Phase = "idle" | "generating" | "ready" | "error";
const phase = ref<Phase>("idle");
const candidates = ref<GeneratedImageCandidate[]>([]);
const errorMessage = ref("");
const applyingId = ref<string | null>(null);
const visual = ref("");

const STATUS_MESSAGES = [
  "Reading the recipe…",
  "Setting the table…",
  "Finding the light…",
  "Plating a few options…",
  "Adding the finishing touches…",
  "Still cooking — good things take a minute…",
];
const elapsed = ref(0);
let timer: ReturnType<typeof setInterval> | undefined;

const statusMessage = computed(() => STATUS_MESSAGES[Math.min(Math.floor(elapsed.value / 6), STATUS_MESSAGES.length - 1)]);
const elapsedLabel = computed(() => {
  const m = Math.floor(elapsed.value / 60);
  const s = String(elapsed.value % 60).padStart(2, "0");
  return `${m}:${s}`;
});

function startTimer() {
  stopTimer();
  elapsed.value = 0;
  timer = setInterval(() => elapsed.value++, 1000);
}

function stopTimer() {
  if (timer) {
    clearInterval(timer);
    timer = undefined;
  }
}

onBeforeUnmount(stopTimer);

function describeError(error: any, fallback: string) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string" && detail) {
    return detail;
  }
  if (typeof detail?.message === "string") {
    return detail.message;
  }
  const status = error?.response?.status;
  if (status === 504 || status === 524) {
    return "The image service took too long to answer. Try again in a moment.";
  }
  if (!error?.response) {
    return "Couldn't reach the server. Check your connection and try again.";
  }
  return fallback;
}

async function generate() {
  if (phase.value === "generating" || !props.slug) {
    return;
  }
  phase.value = "generating";
  errorMessage.value = "";
  startTimer();
  try {
    const { data, error } = await api.recipes.generateImageCandidates(props.slug, {
      count: props.count,
      visual: visual.value.trim() || null,
    });
    if (error || !data?.candidates?.length) {
      errorMessage.value = describeError(error, "The image service didn't return any photos. Try again.");
      phase.value = "error";
      return;
    }
    candidates.value = data.candidates;
    phase.value = "ready";
  }
  finally {
    stopTimer();
  }
}

async function apply(candidate: GeneratedImageCandidate) {
  if (applyingId.value) {
    return;
  }
  applyingId.value = candidate.id;
  try {
    const { data, error } = await api.recipes.applyImageCandidate(props.slug, candidate.id);
    if (error || !data?.image) {
      errorMessage.value = describeError(error, "Couldn't save that photo. Try another one.");
      alert.error(errorMessage.value);
      return;
    }
    emit("applied", data.image);
    alert.success("Cover photo updated");
    open.value = false;
    candidates.value = [];
    phase.value = "idle";
  }
  finally {
    applyingId.value = null;
  }
}

// Opening the picker starts a round straight away; reopening keeps whatever
// is already on screen (including a generation still in flight).
watch(open, (isOpen) => {
  if (isOpen && phase.value !== "ready" && phase.value !== "generating") {
    generate();
  }
});
</script>

<style scoped>
.picker__header {
  display: flex;
  align-items: flex-start;
  padding: 20px 16px 4px 24px;
}

.picker__eyebrow {
  margin: 0;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: rgb(var(--v-theme-primary));
}

.picker__title {
  margin: 2px 0 0;
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 600;
  line-height: 1.2;
}

.picker__body {
  padding: 12px 24px 8px !important;
}

.picker__hint {
  margin: 0 0 10px;
  font-size: 0.9rem;
  color: rgba(var(--v-theme-on-surface), 0.65);
}

.picker__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.picker__tile {
  position: relative;
  aspect-ratio: 4 / 3;
  border-radius: var(--ms-radius-lg);
  overflow: hidden;
  border: 0;
  padding: 0;
  background: rgba(var(--v-theme-on-surface), 0.06);
}

.picker__tile--loading {
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(
    110deg,
    rgba(var(--v-theme-primary), 0.08) 25%,
    rgba(var(--v-theme-primary), 0.2) 45%,
    rgba(var(--v-theme-primary), 0.08) 65%
  );
  background-size: 250% 100%;
  animation: picker-shimmer 1.6s ease-in-out infinite;
}

.picker__sparkle {
  color: rgb(var(--v-theme-primary));
  opacity: 0.7;
  animation: picker-pulse 1.8s ease-in-out infinite;
}

@keyframes picker-shimmer {
  from {
    background-position: 120% 0;
  }
  to {
    background-position: -120% 0;
  }
}

@keyframes picker-pulse {
  0%,
  100% {
    transform: scale(0.9);
    opacity: 0.45;
  }
  50% {
    transform: scale(1.15);
    opacity: 0.9;
  }
}

.picker__status {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 16px 0 8px;
  text-align: center;
}

.picker__status-line {
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 600;
}

.picker__status-time {
  font-size: 0.8rem;
  color: rgba(var(--v-theme-on-surface), 0.6);
  font-variant-numeric: tabular-nums;
}

.picker__tile--option {
  cursor: pointer;
  box-shadow: var(--ms-shadow-sm);
  transition:
    transform 0.15s ease,
    box-shadow 0.15s ease;
  animation: picker-in 0.35s ease both;
}

.picker__tile--option:nth-child(2) {
  animation-delay: 0.08s;
}

.picker__tile--option:nth-child(3) {
  animation-delay: 0.16s;
}

@keyframes picker-in {
  from {
    opacity: 0;
    transform: scale(0.96);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.picker__tile--option:hover:not(:disabled),
.picker__tile--option:focus-visible {
  transform: translateY(-2px);
  box-shadow:
    0 0 0 3px rgb(var(--v-theme-primary)),
    var(--ms-shadow-md);
  outline: none;
}

.picker__tile--option:disabled:not(.picker__tile--applying) {
  opacity: 0.45;
}

.picker__tile--applying {
  box-shadow:
    0 0 0 3px rgb(var(--v-theme-primary)),
    var(--ms-shadow-md);
}

.picker__img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.picker__badge {
  position: absolute;
  left: 8px;
  bottom: 8px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  color: rgb(var(--v-theme-on-surface));
  background: rgba(var(--v-theme-surface), 0.92);
  backdrop-filter: blur(4px);
}

.picker__describe {
  margin-top: 18px;
}

.picker__actions {
  padding: 8px 16px 16px;
}

@media (max-width: 599px) {
  .picker__header {
    padding-left: 16px;
  }
  .picker__body {
    padding: 8px 16px !important;
  }
  .picker__grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }
  .picker__grid > :first-child {
    grid-column: span 2;
  }
}

@media (prefers-reduced-motion: reduce) {
  .picker__tile--loading,
  .picker__sparkle,
  .picker__tile--option {
    animation: none;
  }
}
</style>
