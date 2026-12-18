<template>
  <svg
    viewBox="0 0 512 512"
    xmlns="http://www.w3.org/2000/svg"
    :width="size"
    :height="size"
    role="img"
    aria-label="Mealie"
    class="app-logo-mark"
  >
    <rect width="512" height="512" rx="112" fill="#171311" />
    <path d="M194 250 C194 250 182 384 180 404 C176 426 198 436 256 436 C314 436 336 426 332 404 C330 384 318 250 318 250 Z" fill="#ADC192" />
    <path d="M188 408 C216 428 296 428 324 408 C312 424 200 424 188 408 Z" fill="#8E9C74" />
    <circle cx="188" cy="226" r="54" fill="#526343" />
    <circle cx="324" cy="226" r="54" fill="#526343" />
    <circle cx="256" cy="204" r="70" fill="#526343" />
    <circle cx="148" cy="206" r="50" fill="#8E9C74" />
    <circle cx="170" cy="146" r="54" fill="#8E9C74" />
    <circle cx="224" cy="118" r="58" fill="#8E9C74" />
    <circle cx="288" cy="118" r="58" fill="#8E9C74" />
    <circle cx="344" cy="146" r="54" fill="#8E9C74" />
    <circle cx="362" cy="206" r="50" fill="#8E9C74" />
    <circle cx="256" cy="172" r="76" fill="#8E9C74" />
    <path d="M 392 112 C 366 112 342 130 354 154 C 334 160 332 184 352 192 C 350 208 376 226 416 216 L 436 226 L 436 96 L 392 96 Z" fill="#171311" />
    <rect
      x="218"
      y="74"
      width="68"
      height="34"
      rx="12"
      transform="rotate(-6 252 91)"
      fill="#E0A64E"
    />
    <path d="M 252 100 C 252 110 256 124 259 128 C 262 133 268 133 271 128 C 274 123 272 108 268 96 Z" fill="#E0A64E" />
    <rect
      x="227"
      y="79"
      width="22"
      height="6"
      rx="3"
      transform="rotate(-6 252 91)"
      fill="#EFE6DC"
    />
    <path d="M208 322 C218 308 234 308 244 322" stroke="#171311" stroke-width="8" stroke-linecap="round" fill="none" />
    <circle cx="284" cy="318" r="13" fill="#171311" />
    <circle cx="288" cy="314" r="4.5" fill="#EFE6DC" />
    <circle cx="198" cy="344" r="13" fill="#D9825F" />
    <circle cx="314" cy="344" r="13" fill="#D9825F" />
    <path d="M230 344 C230 382 282 382 282 344 Z" fill="#171311" />
    <path d="M248 344 L252 354 L260 354 L264 344 Z" fill="#EFE6DC" />
    <path d="M242 366 Q256 380 270 366 Z" fill="#D9825F" />
  </svg>
</template>

<script setup lang="ts">
withDefaults(defineProps<{ size?: number | string }>(), { size: 40 });
</script>

<style scoped>
.app-logo-mark {
  display: block;
  flex: none;
}
</style>
