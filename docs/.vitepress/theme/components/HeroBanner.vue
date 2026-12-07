<!--
  @作用: 首页底部的“观测站宣言”毛玻璃横幅卡片
  @视觉与交互: 跨栏玻璃拟态卡片，承接首页三栏特性卡片下方的视觉收尾
  @记忆与状态: 无状态（静态展示组件，通过 <HeroBanner /> 手动嵌入 docs/index.md）
  @修改高频点: 修改宣言文案或内部排版直接编辑本文件 <template>
-->
<template>
  <section class="hero-banner-card">
    <h2 class="banner-title">“连接逻辑与幻想的观测站”</h2>
    <p class="banner-desc">
      这里记录了 180+ 个单文件脚本的重构足迹。每一个算法都是一段旋律，每一个类设计都是一座微型建筑。
    </p>
  </section>
</template>

<style scoped>
/* scoped 属性保证这里的样式只作用于当前横幅组件，绝不污染其他页面 */
.hero-banner-card {
  margin-top: 3rem;
  padding: 2.25rem 2rem;
  background: var(--glass-bg-card, rgba(255, 255, 255, 0.68));
  backdrop-filter: var(--glass-blur, blur(16px));
  border: var(--glass-border, 1px solid rgba(14, 165, 233, 0.22));
  border-radius: 16px;
  box-shadow: var(--glass-shadow, 0 10px 32px rgba(14, 116, 144, 0.1));
  text-align: center;
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.3s ease;
}

.hero-banner-card:hover {
  transform: translateY(-4px);
  border-color: var(--vp-c-brand-1);
}

.banner-title {
  font-family: var(--sanctuary-font-serif);
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  margin: 0 0 0.75rem 0;
  border: none;
  padding: 0;
  color: var(--vp-c-text-1);
}

.banner-desc {
  max-width: 620px;
  margin: 0 auto;
  line-height: 1.75;
  font-size: 0.98rem;
  color: var(--vp-c-text-2);
}
</style>