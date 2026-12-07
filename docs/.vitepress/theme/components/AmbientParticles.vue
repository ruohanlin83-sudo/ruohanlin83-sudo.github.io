<script setup>
import { computed, watch, onMounted, onUnmounted } from 'vue'
import { useData, useRoute } from 'vitepress'

// ============================================================================
// 🎛️ 1. 全站默认调参总控台（平时调整全站视觉效果，只改这里即可）
// ============================================================================
const DEFAULT_CONFIG = {
  // 🌸 白天模式：粉白樱花瓣
  sakura: {
    maxCount: 38,              // 屏幕最大花瓣数量上限
    sizeRange: [6.5, 13.0],    // 花瓣尺寸范围 [最小, 最大]
    fallSpeedRange: [0.42, 0.97], // 下落速度范围
    centerDim: 0.32,           // 飘过屏幕正中央文字区时的透明度保留比例 (0~1)
  },
  // ✨ 黑夜模式：静态微光星辰
  stars: {
    maxCount: 65,              // 背景星辰最大数量
    radiusRange: [1.4, 3.6],   // 星体核心半径范围（已放大）
    haloScale: 6.5,            // 发光光晕扩散倍数（越大光晕越明显）
    brightness: 0.95,          // 整体最大亮度 (0~1)
    centerDim: 0.42,           // 屏幕正中央阅读区亮度保留比例 (0~1)
  },
  // ☄️ 黑夜模式：斜向划过流星
  meteors: {
    maxActive: 2,              // 同屏最多同时存在几颗流星
    intervalFrames: [135, 275], // 出现间隔帧数范围（60帧 ≈ 1秒）
    speedRange: [7.5, 14.0],   // 流星划过速度范围
    lengthRange: [180, 360],   // 流星尾迹拉丝长度范围（已加长）
    widthRange: [2.2, 3.8],    // 流星线条粗细范围（已加粗）
    headGlowScale: 8.5,        // 流星头部发光光球倍数（已放大）
    centerDim: 0.48,           // 划过中央阅读区时的透明度保留比例 (0~1)
  },
}

// ============================================================================
// 🔌 2. 外部传参接口（单页需要特殊密度/亮度时，通过 :overrides 局部覆盖）
// ============================================================================
const props = defineProps({
  overrides: {
    type: Object,
    default: () => ({}),
  },
})

// 合流后的最终生效配置
const cfg = computed(() => ({
  sakura: { ...DEFAULT_CONFIG.sakura, ...(props.overrides.sakura || {}) },
  stars: { ...DEFAULT_CONFIG.stars, ...(props.overrides.stars || {}) },
  meteors: { ...DEFAULT_CONFIG.meteors, ...(props.overrides.meteors || {}) },
}))

// 区间随机数辅助工具
const randRange = ([min, max]) => min + Math.random() * (max - min)

// ============================================================================
// 3. 粒子引擎底层逻辑（以下区域无需手动修改）
// ============================================================================
const { isDark } = useData()
const route = useRoute()

let canvasEl = null
let ctx = null
let rafId = 0
let w = 0
let h = 0
let dpr = 1

let petals = []
let stars = []
let meteors = []
let meteorCooldown = 80
let mode = 'sakura'
let paused = false

const mouse = { x: 0, y: 0, tx: 0, ty: 0 }

function createPetal(initialSpread = false) {
  const c = cfg.value.sakura
  const depth = 0.45 + Math.random() * 0.75
  const palettes = [
    ['rgba(255, 250, 252, 0.92)', 'rgba(253, 224, 236, 0.78)', 'rgba(249, 168, 212, 0.45)'],
    ['rgba(255, 245, 248, 0.90)', 'rgba(251, 207, 232, 0.75)', 'rgba(244, 114, 182, 0.38)'],
    ['rgba(255, 255, 255, 0.94)', 'rgba(254, 235, 242, 0.80)', 'rgba(251, 182, 206, 0.42)'],
  ]
  const tone = palettes[Math.floor(Math.random() * palettes.length)]

  return {
    x: Math.random() * (w + 160) - 80,
    y: initialSpread ? Math.random() * h : -24 - Math.random() * 60,
    size: randRange(c.sizeRange) * depth,
    vy: randRange(c.fallSpeedRange) * depth,
    vxBase: (-0.18 + Math.random() * 0.48) * depth,
    swayAmp1: (0.28 + Math.random() * 0.55) * depth,
    swayFreq1: 0.008 + Math.random() * 0.012,
    swayPhase1: Math.random() * Math.PI * 2,
    swayAmp2: (0.12 + Math.random() * 0.25) * depth,
    swayFreq2: 0.019 + Math.random() * 0.022,
    swayPhase2: Math.random() * Math.PI * 2,
    rot: Math.random() * Math.PI * 2,
    rotSpeed: (Math.random() - 0.5) * 0.026,
    flip: Math.random() * Math.PI * 2,
    flipSpeed: 0.015 + Math.random() * 0.025,
    baseAlpha: (0.42 + Math.random() * 0.38) * Math.min(1, depth + 0.15),
    tone,
    tick: Math.random() * 1000,
  }
}

function createStar() {
  const c = cfg.value.stars
  const starColors = [
    { core: '#ffffff', halo: 'rgba(56, 189, 248, 0.55)' },
    { core: '#fff1f2', halo: 'rgba(244, 114, 182, 0.50)' },
    { core: '#ecfdf5', halo: 'rgba(52, 211, 153, 0.45)' },
    { core: '#f8fafc', halo: 'rgba(192, 132, 252, 0.50)' },
  ]
  const color = starColors[Math.floor(Math.random() * starColors.length)]
  const depth = 0.35 + Math.random() * 0.75

  return {
    x: Math.random() * w,
    y: Math.random() * h,
    r: randRange(c.radiusRange) * depth,
    vx: (Math.random() - 0.5) * 0.08 * depth,
    vy: (-0.03 - Math.random() * 0.08) * depth,
    depth,
    color,
    twinklePhase: Math.random() * Math.PI * 2,
    twinkleSpeed: 0.012 + Math.random() * 0.022,
  }
}

function createMeteor() {
  const c = cfg.value.meteors
  const meteorTones = [
    { head: '#ffffff', mid: 'rgba(125, 211, 252, 0.88)', tail: 'rgba(56, 189, 248, 0)' },
    { head: '#fff1f2', mid: 'rgba(249, 168, 212, 0.85)', tail: 'rgba(244, 114, 182, 0)' },
    { head: '#f8fafc', mid: 'rgba(216, 180, 254, 0.85)', tail: 'rgba(192, 132, 252, 0)' },
    { head: '#ecfdf5', mid: 'rgba(110, 231, 183, 0.80)', tail: 'rgba(52, 211, 153, 0)' },
  ]
  const tone = meteorTones[Math.floor(Math.random() * meteorTones.length)]

  const spawnFromTop = Math.random() > 0.3
  const startX = spawnFromTop ? w * (0.15 + Math.random() * 0.95) : w + 30
  const startY = spawnFromTop ? -20 : h * (Math.random() * 0.45)

  const angle = Math.PI * (0.76 + Math.random() * 0.09)
  const speed = randRange(c.speedRange)
  const maxLife = 55 + Math.floor(Math.random() * 45)

  return {
    x: startX,
    y: startY,
    vx: Math.cos(angle) * speed,
    vy: Math.sin(angle) * speed,
    length: randRange(c.lengthRange),
    width: randRange(c.widthRange),
    life: 0,
    maxLife,
    tone,
  }
}

function initPopulations() {
  const petalCount = Math.min(cfg.value.sakura.maxCount, Math.max(16, Math.floor(w / 42)))
  const starCount = Math.min(cfg.value.stars.maxCount, Math.max(30, Math.floor((w * h) / 28000)))

  petals = Array.from({ length: petalCount }, () => createPetal(true))
  stars = Array.from({ length: starCount }, () => createStar())
  meteors = []
}

function drawPetal(p) {
  const c = cfg.value.sakura
  p.tick += 1
  p.y += p.vy
  const wind =
    Math.sin(p.tick * p.swayFreq1 + p.swayPhase1) * p.swayAmp1 +
    Math.cos(p.tick * p.swayFreq2 + p.swayPhase2) * p.swayAmp2
  p.x += p.vxBase + wind
  p.rot += p.rotSpeed
  p.flip += p.flipSpeed

  if (p.y > h + 28 || p.x < -90 || p.x > w + 90) {
    Object.assign(p, createPetal(false))
    return
  }

  const centerDistRatio = Math.abs(p.x - w * 0.5) / (w * 0.5)
  const contentDimFactor = c.centerDim + (1 - c.centerDim) * Math.min(1, Math.pow(centerDistRatio / 0.82, 1.6))
  const finalAlpha = p.baseAlpha * contentDimFactor
  if (finalAlpha < 0.03) return

  const scaleY = 0.35 + 0.65 * Math.abs(Math.cos(p.flip))

  ctx.save()
  ctx.translate(p.x, p.y)
  ctx.rotate(p.rot)
  ctx.scale(1, scaleY)
  ctx.globalAlpha = finalAlpha

  const s = p.size
  const grad = ctx.createRadialGradient(-s * 0.2, -s * 0.2, s * 0.08, 0, 0, s * 1.15)
  grad.addColorStop(0, p.tone[0])
  grad.addColorStop(0.58, p.tone[1])
  grad.addColorStop(1, p.tone[2])

  ctx.fillStyle = grad
  ctx.beginPath()
  ctx.moveTo(0, -s)
  ctx.bezierCurveTo(s * 0.85, -s * 0.75, s * 0.95, s * 0.35, 0, s)
  ctx.bezierCurveTo(-s * 0.95, s * 0.35, -s * 0.85, -s * 0.75, 0, -s)
  ctx.fill()
  ctx.restore()
}

function drawStar(s) {
  const c = cfg.value.stars
  s.x += s.vx
  s.y += s.vy
  s.twinklePhase += s.twinkleSpeed

  if (s.y < -10) s.y = h + 10
  if (s.x < -10) s.x = w + 10
  if (s.x > w + 10) s.x = -10

  const px = s.x - mouse.x * 14 * s.depth
  const py = s.y - mouse.y * 10 * s.depth

  const centerDistRatio = Math.abs(px - w * 0.5) / (w * 0.5)
  const contentDim = c.centerDim + (1 - c.centerDim) * Math.min(1, centerDistRatio / 0.85)
  const pulse = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(s.twinklePhase))
  const alpha = Math.min(1, pulse * contentDim * c.brightness)
  const haloR = s.r * c.haloScale

  ctx.save()
  ctx.globalAlpha = alpha
  const grad = ctx.createRadialGradient(px, py, 0, px, py, haloR)
  grad.addColorStop(0, s.color.core)
  grad.addColorStop(0.32, s.color.halo)
  grad.addColorStop(1, 'rgba(0, 0, 0, 0)')

  ctx.fillStyle = grad
  ctx.beginPath()
  ctx.arc(px, py, haloR, 0, Math.PI * 2)
  ctx.fill()
  ctx.restore()
}

function updateAndDrawMeteors() {
  const c = cfg.value.meteors
  meteorCooldown--
  if (meteorCooldown <= 0 && meteors.length < c.maxActive) {
    meteors.push(createMeteor())
    meteorCooldown = Math.floor(randRange(c.intervalFrames))
  }

  for (let i = meteors.length - 1; i >= 0; i--) {
    const m = meteors[i]
    m.x += m.vx
    m.y += m.vy
    m.life++

    const progress = m.life / m.maxLife
    let env = 1
    if (progress < 0.2) env = progress / 0.2
    else if (progress > 0.65) env = Math.max(0, (1 - progress) / 0.35)

    const centerDistRatio = Math.abs(m.x - w * 0.5) / (w * 0.5)
    const contentDim = c.centerDim + (1 - c.centerDim) * Math.min(1, centerDistRatio / 0.8)
    const alpha = env * contentDim * 0.95

    if (m.life >= m.maxLife || m.x < -300 || m.y > h + 300 || alpha <= 0.01) {
      meteors.splice(i, 1)
      continue
    }

    const speedMag = Math.hypot(m.vx, m.vy)
    const dirX = m.vx / speedMag
    const dirY = m.vy / speedMag
    const curLen = m.length * (0.45 + 0.55 * env)
    const tailX = m.x - dirX * curLen
    const tailY = m.y - dirY * curLen

    ctx.save()
    ctx.globalAlpha = alpha

    const lineGrad = ctx.createLinearGradient(m.x, m.y, tailX, tailY)
    lineGrad.addColorStop(0, m.tone.head)
    lineGrad.addColorStop(0.28, m.tone.mid)
    lineGrad.addColorStop(1, m.tone.tail)

    ctx.strokeStyle = lineGrad
    ctx.lineWidth = m.width
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(m.x, m.y)
    ctx.lineTo(tailX, tailY)
    ctx.stroke()

    const glowR = m.width * c.headGlowScale
    const headGrad = ctx.createRadialGradient(m.x, m.y, 0, m.x, m.y, glowR)
    headGrad.addColorStop(0, '#ffffff')
    headGrad.addColorStop(0.35, m.tone.mid)
    headGrad.addColorStop(1, 'rgba(0, 0, 0, 0)')

    ctx.fillStyle = headGrad
    ctx.beginPath()
    ctx.arc(m.x, m.y, glowR, 0, Math.PI * 2)
    ctx.fill()

    ctx.restore()
  }
}

function renderLoop() {
  if (!paused && ctx) {
    ctx.clearRect(0, 0, w, h)
    mouse.x += (mouse.tx - mouse.x) * 0.04
    mouse.y += (mouse.ty - mouse.y) * 0.04

    if (mode === 'sakura') {
      for (let i = 0; i < petals.length; i++) drawPetal(petals[i])
    } else {
      for (let i = 0; i < stars.length; i++) drawStar(stars[i])
      updateAndDrawMeteors()
    }
  }
  rafId = requestAnimationFrame(renderLoop)
}

function syncEnvironmentState() {
  mode = isDark.value ? 'stars' : 'sakura'
  const isAetheriumPage = route.path.includes('/aetherium')
  paused = isAetheriumPage || (typeof document !== 'undefined' && document.hidden)
  if (paused && ctx) {
    ctx.clearRect(0, 0, w, h)
    meteors = []
  }
}

watch([isDark, () => route.path], syncEnvironmentState)

onMounted(() => {
  canvasEl = document.getElementById('ambient-particles-canvas')
  if (!canvasEl) return
  ctx = canvasEl.getContext('2d')
  dpr = Math.min(window.devicePixelRatio || 1, 2)

  const handleResize = () => {
    w = window.innerWidth
    h = window.innerHeight
    canvasEl.width = w * dpr
    canvasEl.height = h * dpr
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    if (petals.length === 0) initPopulations()
  }

  const handleMouseMove = (e) => {
    mouse.tx = (e.clientX / (w || 1) - 0.5) * 2
    mouse.ty = (e.clientY / (h || 1) - 0.5) * 2
  }

  const handleVisibility = () => syncEnvironmentState()

  handleResize()
  syncEnvironmentState()

  window.addEventListener('resize', handleResize)
  window.addEventListener('mousemove', handleMouseMove, { passive: true })
  document.addEventListener('visibilitychange', handleVisibility)

  rafId = requestAnimationFrame(renderLoop)

  onUnmounted(() => {
    cancelAnimationFrame(rafId)
    window.removeEventListener('resize', handleResize)
    window.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('visibilitychange', handleVisibility)
  })
})
</script>

<template>
  <canvas
    id="ambient-particles-canvas"
    class="ambient-particles-canvas"
    aria-hidden="true"
  ></canvas>
</template>

<style scoped>
.ambient-particles-canvas {
  position: fixed;
  inset: 0;
  width: 100vw;
  height: 100vh;
  z-index: 0;
  pointer-events: none;
}
</style>
