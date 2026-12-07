<!--
  @作用: 全屏启动视频遮罩与流光棱镜按钮
  @视觉与交互: 暗夜渐变遮罩 + 多层混合旋转流光按钮(ENTER)，点击后全屏播放 /intro.mp4，右上角带跳过按钮，播完平滑淡出
  @记忆与状态: 使用 sessionStorage('sanctuary_intro_played')，同一浏览器标签页会话内只触发一次
  @修改高频点: 换视频改 <video src="/intro.mp4">；改按钮文字需同步改 <button> 和 .text-overlay 两处
-->
<template>
  <Transition name="splash-fade">
    <div v-if="showSplash" class="intro-splash-overlay">

      <!-- 阶段 1：未点击前，展示标题与流光棱镜启动按钮 -->
      <div v-if="!isPlaying" class="start-screen">
        <div class="splash-title">NARRARCH'S SANCTUARY</div>
        <p class="splash-subtitle">计算美学与工程实验室</p>

        <!-- 优化后的液态流光棱镜按钮（点击任意区域即可触发启动视频） -->
        <div class="btn-wrapper" @click="startIntro">
          <div class="light"></div>
          <div class="gradient-layer" style="animation-delay: 0s; animation-duration: 22s;"></div>
          <div class="gradient-layer" style="animation-delay: 0.3s; animation-duration: 15s;"></div>
          <div class="gradient-layer" style="animation-delay: 0.8s; animation-duration: 25s;"></div>
          <div class="gradient-layer" style="animation-delay: 1.4s; animation-duration: 18s;"></div>
          <button type="button" class="gradient-btn">ENTER</button>
          <div class="text-overlay">ENTER</div>
        </div>

        <button type="button" class="direct-skip-link" @click="finishIntro">
          跳过片头，直接进入 →
        </button>
      </div>

      <!-- 阶段 2：点击后，全屏播放启动视频 -->
      <div v-show="isPlaying" class="video-container">
        <video
          ref="videoRef"
          src="/intro.mp4"
          class="intro-video"
          playsinline
          preload="auto"
          @ended="finishIntro"
        ></video>

        <button type="button" class="skip-btn" @click="finishIntro">
          跳过动画 ⏭
        </button>
      </div>

    </div>
  </Transition>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const showSplash = ref(false)
const isPlaying = ref(false)
const videoRef = ref(null)

onMounted(() => {
  // 同一浏览器标签页会话内只展示一次启动动画
  const hasEntered = sessionStorage.getItem('sanctuary_intro_played')
  if (!hasEntered) {
    showSplash.value = true
  }
})

const startIntro = () => {
  isPlaying.value = true
  if (videoRef.value) {
    videoRef.value.currentTime = 0
    videoRef.value.play().catch(() => {
      finishIntro()
    })
  }
}

const finishIntro = () => {
  if (videoRef.value) {
    videoRef.value.pause()
  }
  sessionStorage.setItem('sanctuary_intro_played', 'true')
  showSplash.value = false
}
</script>

<style scoped>
/* 1. 全屏深空暗夜遮罩（保证流光按钮的混合模式完美显色） */
.intro-splash-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: radial-gradient(circle at center, #141926 0%, #07090f 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #f8fafc;
}

.start-screen {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.splash-title {
  font-family: var(--sanctuary-font-serif, Georgia, serif);
  font-size: 2.1rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  background: linear-gradient(120deg, #e0f2fe 10%, #38bdf8 55%, #d4af37 95%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.splash-subtitle {
  font-size: 0.95rem;
  color: #94a3b8;
  letter-spacing: 0.14em;
  margin: -6px 0 12px 0;
}

/* 2. 液态流光棱镜按钮样式（已做层级隔离与交互优化） */
.btn-wrapper {
  --rad: 36px;
  --color-wrapper-border: rgba(255, 255, 255, 0.85);
  --color-btn-bg: #f00;
  --color-btn-text: #000;
  --color-btn-text-shadow: #fff;
  --color-btn-inset-shadow: #558;
  --color-layer-a: #fff;
  --color-layer-b: #00f;
  --color-overlay-text: #000;
  --color-overlay-glow: #fff;
  --color-overlay-shadow: #0004;
  --color-overlay-highlight: #fff5;

  position: relative;
  isolation: isolate; /* 关键优化：锁定混合模式在按钮内部，不与外层黑幕打架 */
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: clip;
  overflow-clip-margin: 4px;

  border: 2px solid var(--color-wrapper-border);
  border-radius: var(--rad);
  box-shadow: 0 0 28px rgba(56, 189, 248, 0.35);

  font-family: "Inter", sans-serif;
  font-size: 1.35rem;
  font-weight: 700;
  cursor: pointer;
  user-select: none;

  filter: saturate(0.68) brightness(1.75);
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.3s ease;
}

.btn-wrapper:hover {
  transform: scale(1.04);
  box-shadow: 0 0 42px rgba(125, 211, 252, 0.65);
}

.btn-wrapper:active {
  transform: scale(0.97);
}

.gradient-btn {
  position: relative;
  z-index: 0;
  padding: 14px 48px;
  border: none;
  border-radius: var(--rad);

  font-family: inherit;
  font-size: inherit;
  font-weight: inherit;
  letter-spacing: 0.22em;
  text-indent: 0.22em; /* 补偿 letter-spacing 造成的右偏，让文字绝对居中 */

  color: var(--color-btn-text);
  background-color: var(--color-btn-bg);
  box-shadow: inset 0 0 10px 9px var(--color-btn-inset-shadow);
  text-shadow: 0 1px 3px var(--color-btn-text-shadow);

  cursor: pointer;
  mix-blend-mode: color-dodge;
  transition: color 0.3s ease, text-shadow 0.3s ease;
}

.gradient-layer {
  position: absolute;
  pointer-events: none;
  left: -160px;
  width: 500%;
  aspect-ratio: 1;

  background: radial-gradient(
    ellipse at 65% 180%,
    var(--color-layer-a),
    var(--color-layer-b),
    var(--color-layer-a),
    var(--color-layer-b),
    var(--color-layer-a),
    var(--color-layer-b),
    var(--color-layer-a),
    var(--color-layer-b),
    var(--color-layer-a)
  );

  mix-blend-mode: difference;
  animation: rotate 8s linear infinite;
}

.gradient-layer:last-of-type {
  mix-blend-mode: color-dodge;
}

@keyframes rotate {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.text-overlay {
  position: absolute;
  pointer-events: none;
  z-index: 2;

  padding: 14px 48px;
  border-radius: var(--rad);

  font-family: inherit;
  font-size: inherit;
  font-weight: inherit;
  letter-spacing: 0.22em;
  text-indent: 0.22em;

  color: var(--color-overlay-text);
  text-shadow: 0 0 4px var(--color-overlay-glow);
  box-shadow:
    inset 0 -4px 4px 0 var(--color-overlay-shadow),
    inset 0 4px 4px 0 var(--color-overlay-highlight);

  mix-blend-mode: multiply;
  transition: transform 0.3s ease;
  animation: opacityPulse 5s ease infinite;
}

.btn-wrapper:hover .text-overlay {
  transform: scale(1.08);
}

.btn-wrapper:hover .gradient-btn,
.btn-wrapper:active .gradient-btn {
  color: #0000;
  text-shadow: 0 0 0 #0000;
}

.btn-wrapper:active .text-overlay {
  transform: scale(0.95);
}

.light {
  position: absolute;
  pointer-events: none;
  z-index: 1;
  border-radius: 50px;
  width: 80%;
  height: 1.9rem;
  background-color: #fff5;
  filter: blur(5px);
  animation: pulse 3s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.1; }
}

@keyframes opacityPulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 3. 底部低调跳过链接与视频全屏容器 */
.direct-skip-link {
  margin-top: 8px;
  background: transparent;
  border: none;
  color: #64748b;
  font-size: 0.82rem;
  letter-spacing: 0.08em;
  cursor: pointer;
  transition: color 0.2s;
}

.direct-skip-link:hover {
  color: #cbd5e1;
}

.video-container {
  position: relative;
  width: 100%;
  height: 100%;
  background: #000;
}

.intro-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.skip-btn {
  position: absolute;
  top: 28px;
  right: 32px;
  z-index: 10;
  padding: 8px 18px;
  font-size: 0.85rem;
  color: #f8fafc;
  background: rgba(15, 23, 42, 0.65);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 20px;
  cursor: pointer;
  transition: background 0.2s, border-color 0.2s;
}

.skip-btn:hover {
  background: rgba(2, 132, 199, 0.75);
  border-color: #38bdf8;
}

.splash-fade-leave-active {
  transition: opacity 0.65s cubic-bezier(0.16, 1, 0.3, 1);
}

.splash-fade-leave-to {
  opacity: 0;
}
</style>