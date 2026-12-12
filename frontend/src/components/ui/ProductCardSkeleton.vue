<script setup lang="ts">
// Vue SFC port of the React ProductCardSkeleton design.
</script>

<template>
  <div
    class="product-card-skeleton"
    data-test="skeleton-card"
    aria-hidden="true"
  >
    <div class="pcs-image sk-block skeleton-shimmer"></div>
    <div class="pcs-body">
      <div class="pcs-badge sk-block skeleton-shimmer"></div>
      <div class="pcs-lines">
        <div class="pcs-line-lg sk-block skeleton-shimmer"></div>
        <div class="pcs-line-md sk-block skeleton-shimmer"></div>
      </div>
      <div class="pcs-meta sk-block skeleton-shimmer"></div>
      <div class="pcs-footer">
        <div class="pcs-stats">
          <div class="pcs-stat-sm sk-block skeleton-shimmer"></div>
          <div class="pcs-stat-lg sk-block skeleton-shimmer"></div>
        </div>
        <div class="pcs-button sk-block skeleton-shimmer"></div>
      </div>
    </div>
  </div>
</template>
