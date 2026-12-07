<!--
  @作用: 顶部导航栏左上角标题旁的动态 GIF 表情徽章
  @视觉与交互: 紧跟在网站标题右侧，鼠标悬停时 Q 弹放大并轻微旋转
  @记忆与状态: 无状态（纯视觉氛围装饰）
  @修改高频点: 更换动图只需替换 docs/public/mascot.gif 或修改 <img> 的 src 路径
-->
<template>
  <div class="nav-mascot-wrapper" title="观测站运行中 ~">
    <img src="/mascot.gif" alt="Mascot GIF" class="nav-mascot-gif" />
  </div>
</template>

<style scoped>
.nav-mascot-wrapper {
  display: inline-flex;
  align-items: center;
  margin-left: 10px;
  cursor: pointer;
}

.nav-mascot-gif {
  width: 34px;
  height: 34px;
  object-fit: contain;
  border-radius: 8px;
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* 鼠标放上去时 Q 弹放大一下 */
.nav-mascot-wrapper:hover .nav-mascot-gif {
  transform: scale(1.22) rotate(6deg);
}
</style>