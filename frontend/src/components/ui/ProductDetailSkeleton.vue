<script setup lang="ts">
// Vue SFC port of the React ProductDetailSkeleton design.
</script>

<template>
  <div
    class="product-detail-skeleton"
    data-test="detail-skeleton"
    aria-hidden="true"
  >
    <div class="pds-gallery">
      <div class="pds-image sk-block skeleton-shimmer"></div>
    </div>
    <div class="pds-info">
      <div class="pds-badge sk-block skeleton-shimmer"></div>
      <div class="pds-title sk-block skeleton-shimmer"></div>
      <div class="pds-lines">
        <div class="pds-line-full sk-block skeleton-shimmer"></div>
        <div class="pds-line-wide sk-block skeleton-shimmer"></div>
        <div class="pds-line-short sk-block skeleton-shimmer"></div>
      </div>
      <div class="pds-box sk-block skeleton-shimmer"></div>
      <div class="pds-actions">
        <div class="pds-button sk-block skeleton-shimmer"></div>
      </div>
    </div>
  </div>
</template>
