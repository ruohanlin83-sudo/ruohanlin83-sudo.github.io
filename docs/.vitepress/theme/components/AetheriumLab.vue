<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

// ============================================================================
// 1. 响应式状态管理
// ============================================================================
const THEMES = [
  { id: 'obsidian', label: 'OBSIDIAN' },
  { id: 'sakura', label: 'SAKURA' },
  { id: 'emerald', label: 'EMERALD' },
]
const QUOTES = [
  '“数学是宇宙的源代码，而代码是我们用来凝视宇宙的光学望远镜。”',
  '“在冰冷的矩阵与微积分之中，构筑唯美且具象的数字世界。”',
  '“三颗质量相等的恒星，在零角动量的约束下，竟能跳出永不相撞的 8 字形永恒之舞。”',
  '“混沌并非无序，它是确定性方程在相空间中折叠出的无限精密。”',
  '“每一行优雅的算法，都是人类写给熵增宇宙的一封情书。”',
]

const themeIdx = ref(0)
const currentTheme = ref('obsidian')
const themeLabel = ref('OBSIDIAN')
const audioEnabled = ref(false)
const quoteIdx = ref(0)
const scrambleDisplay = ref('AETHERIUM')

// HUD 遥测数据
const hudFps = ref('60 FPS')
const hudMouse = ref('0.00, 0.00')

// LAB 01: N-Body 控台状态
const nbPreset = ref('figure8')
const nbRunning = ref(true)
const nbTrails = ref(true)
const nbSpeed = ref(1.0)
const nbG = ref(1.0)
const nbMass = ref(1.0)
const nbTime = ref('0.000 s')
const nbCount = ref(3)
const nbEnergy = ref('-1.2870')
const nbDrift = ref('0.000%')

// LAB 02: Flow Field 控台状态
const flPalette = ref('cyberRose')
const flScale = ref(0.0045)
const flSpeed = ref(1.8)
const flFade = ref(0.04)

// Canvas Refs
const galaxyCanvas = ref(null)
const lorenzCanvas = ref(null)
const nbodyCanvas = ref(null)
const flowCanvas = ref(null)

// 内部控制句柄（用于按钮调用与卸载清理）
let triggerWarpFn = null
let loadNBodyPresetFn = null
let clearNBodyFn = null
let updateFlowPaletteFn = null
let reseedFlowFn = null
let clearFlowFn = null
let exportFlowFn = null

const cleanups = []

// ============================================================================
// 2. Web Audio 深空合成器（零外部音频文件）
// ============================================================================
let audioCtx = null
let droneNodes = null

function ensureAudioCtx() {
  if (typeof window === 'undefined') return null
  if (!audioCtx) {
    const AudioContext = window.AudioContext || window.webkitAudioContext
    if (AudioContext) audioCtx = new AudioContext()
  }
  if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume()
  return audioCtx
}

function startAmbientDrone() {
  const ctx = ensureAudioCtx()
  if (!ctx || droneNodes) return
  const master = ctx.createGain()
  master.gain.setValueAtTime(0.0001, ctx.currentTime)
  master.gain.exponentialRampToValueAtTime(0.055, ctx.currentTime + 1.4)

  const filter = ctx.createBiquadFilter()
  filter.type = 'lowpass'
  filter.frequency.setValueAtTime(340, ctx.currentTime)

  const freqs = [110, 164.81, 246.94]
  const oscs = freqs.map((f, idx) => {
    const osc = ctx.createOscillator()
    osc.type = idx === 0 ? 'sine' : 'triangle'
    osc.frequency.setValueAtTime(f, ctx.currentTime)
    osc.connect(filter)
    osc.start()
    return osc
  })

  filter.connect(master)
  master.connect(ctx.destination)
  droneNodes = { oscs, master }
}

function stopAmbientDrone(immediate = false) {
  if (!droneNodes || !audioCtx) return
  const { oscs, master } = droneNodes
  if (immediate) {
    oscs.forEach((o) => { try { o.stop() } catch (_) {} })
  } else {
    master.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.4)
    setTimeout(() => {
      oscs.forEach((o) => { try { o.stop() } catch (_) {} })
    }, 450)
  }
  droneNodes = null
}

function playChime(freq = 528) {
  if (!audioEnabled.value) return
  const ctx = ensureAudioCtx()
  if (!ctx) return
  const now = ctx.currentTime
  const osc = ctx.createOscillator()
  const gain = ctx.createGain()
  osc.type = 'sine'
  osc.frequency.setValueAtTime(freq, now)
  osc.frequency.exponentialRampToValueAtTime(freq * 1.25, now + 0.18)
  gain.gain.setValueAtTime(0.055, now)
  gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.36)
  osc.connect(gain)
  gain.connect(ctx.destination)
  osc.start(now)
  osc.stop(now + 0.38)
}

function toggleAudio() {
  audioEnabled.value = !audioEnabled.value
  if (audioEnabled.value) {
    startAmbientDrone()
    playChime(528)
  } else {
    stopAmbientDrone()
  }
}

// ============================================================================
// 3. UI 交互方法
// ============================================================================
function cycleTheme() {
  themeIdx.value = (themeIdx.value + 1) % THEMES.length
  currentTheme.value = THEMES[themeIdx.value].id
  themeLabel.value = THEMES[themeIdx.value].label
  playChime(493.88)
}

function triggerHyperdrive() {
  if (triggerWarpFn) triggerWarpFn()
  playChime(740)
}

function cycleQuote() {
  quoteIdx.value = (quoteIdx.value + 1) % QUOTES.length
  playChime(587)
}

function scrollToSection(id) {
  const el = document.getElementById(id)
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function selectNBodyPreset(name) {
  nbPreset.value = name
  if (loadNBodyPresetFn) loadNBodyPresetFn(name)
  playChime(440)
}

function selectFlowPalette(name) {
  flPalette.value = name
  if (updateFlowPaletteFn) updateFlowPaletteFn(name)
  playChime(587)
}

// 聚光灯边框 + 3D 卡片倾斜
function handleCardMove(e, tilt = false) {
  const card = e.currentTarget
  const rect = card.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  card.style.setProperty('--mx', `${x}px`)
  card.style.setProperty('--my', `${y}px`)
  if (tilt) {
    const rx = (y / rect.height - 0.5) * -6
    const ry = (x / rect.width - 0.5) * 6
    card.style.transform = `perspective(1000px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-3px)`
  }
}

function handleCardLeave(e, tilt = false) {
  if (tilt) e.currentTarget.style.transform = ''
}

// ============================================================================
// 4. 挂载并初始化四个物理/生成艺术引擎（均附带完整清理）
// ============================================================================
onMounted(() => {
  // 标题解码动画
  const targetText = 'AETHERIUM'
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789◈✦∆ΩΣ'
  let iter = 0
  const scrambleTimer = setInterval(() => {
    scrambleDisplay.value = targetText
      .split('')
      .map((ch, idx) => (idx < iter ? targetText[idx] : chars[Math.floor(Math.random() * chars.length)]))
      .join('')
    iter += 0.35
    if (iter >= targetText.length) {
      clearInterval(scrambleTimer)
      scrambleDisplay.value = targetText
    }
  }, 32)
  cleanups.push(() => clearInterval(scrambleTimer))

  // --------------------------------------------------------------------------
  // Engine A: 3D 螺旋星系背景 & 曲率跃迁
  // --------------------------------------------------------------------------
  if (galaxyCanvas.value) {
    const canvas = galaxyCanvas.value
    const ctx = canvas.getContext('2d')
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    let w = window.innerWidth
    let h = window.innerHeight

    const resize = () => {
      w = window.innerWidth
      h = window.innerHeight
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const STAR_COUNT = 1500
    const palette = ['#38bdf8', '#f472b6', '#34d399', '#e2e8f0', '#c084fc']
    const createStar = (randomZ) => {
      const arm = Math.floor(Math.random() * 4)
      const radius = Math.pow(Math.random(), 0.72) * 900 + 30
      const angle = (arm * Math.PI) / 2 + radius * 0.0042 + (Math.random() - 0.5) * 0.65
      return {
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius * 0.62,
        z: randomZ ? Math.random() * 1400 + 60 : 1450,
        size: Math.random() * 1.9 + 0.4,
        color: palette[Math.floor(Math.random() * palette.length)],
        twinkle: Math.random() * Math.PI * 2,
      }
    }
    const stars = Array.from({ length: STAR_COUNT }, () => createStar(true))
    const mouse = { x: 0, y: 0, tx: 0, ty: 0 }

    const onMouseMove = (e) => {
      mouse.tx = (e.clientX / w - 0.5) * 2
      mouse.ty = (e.clientY / h - 0.5) * 2
      hudMouse.value = `${mouse.tx.toFixed(2)}, ${mouse.ty.toFixed(2)}`
    }
    window.addEventListener('mousemove', onMouseMove)

    let warpSpeed = 1.4
    let targetWarp = 1.4
    let warpTimer = null
    triggerWarpFn = () => {
      targetWarp = 28
      clearTimeout(warpTimer)
      warpTimer = setTimeout(() => { targetWarp = 1.4 }, 2400)
    }

    let rot = 0
    let lastTime = performance.now()
    let frames = 0
    let fpsAccum = 0
    let rafId = 0

    const animate = (now) => {
      const dt = Math.min((now - lastTime) / 1000, 0.05)
      lastTime = now
      frames++
      fpsAccum += dt
      if (fpsAccum >= 0.5) {
        hudFps.value = `${Math.round(frames / fpsAccum)} FPS`
        frames = 0
        fpsAccum = 0
      }

      mouse.x += (mouse.tx - mouse.x) * 0.05
      mouse.y += (mouse.ty - mouse.y) * 0.05
      warpSpeed += (targetWarp - warpSpeed) * 0.06
      rot += 0.00055 * (1 + warpSpeed * 0.15)

      ctx.fillStyle = warpSpeed > 6 ? 'rgba(4, 6, 13, 0.22)' : 'rgba(5, 7, 14, 0.42)'
      ctx.fillRect(0, 0, w, h)

      const cx = w * 0.5 - mouse.x * 90
      const cy = h * 0.5 - mouse.y * 60
      const cosR = Math.cos(rot)
      const sinR = Math.sin(rot)
      const fov = 560

      for (let i = 0; i < STAR_COUNT; i++) {
        const s = stars[i]
        const prevZ = s.z
        s.z -= warpSpeed * 60 * dt
        if (s.z <= 20) {
          Object.assign(s, createStar(false))
          continue
        }
        const rx = s.x * cosR - s.y * sinR
        const ry = s.x * sinR + s.y * cosR
        const scale = fov / s.z
        const sx = cx + rx * scale
        const sy = cy + ry * scale
        if (sx < -60 || sx > w + 60 || sy < -60 || sy > h + 60) continue

        const alpha = Math.min(1, (1 - s.z / 1500) * 1.35) * (0.75 + 0.25 * Math.sin(now * 0.003 + s.twinkle))
        const r = Math.max(0.4, s.size * scale * 0.72)

        if (warpSpeed > 4.5) {
          const prevScale = fov / (prevZ + warpSpeed * 2.4)
          ctx.strokeStyle = s.color
          ctx.globalAlpha = alpha * 0.85
          ctx.lineWidth = r
          ctx.beginPath()
          ctx.moveTo(cx + rx * prevScale, cy + ry * prevScale)
          ctx.lineTo(sx, sy)
          ctx.stroke()
        } else {
          ctx.fillStyle = s.color
          ctx.globalAlpha = alpha
          ctx.beginPath()
          ctx.arc(sx, sy, r, 0, Math.PI * 2)
          ctx.fill()
        }
      }
      ctx.globalAlpha = 1
      rafId = requestAnimationFrame(animate)
    }
    rafId = requestAnimationFrame(animate)

    cleanups.push(() => {
      cancelAnimationFrame(rafId)
      clearTimeout(warpTimer)
      window.removeEventListener('resize', resize)
      window.removeEventListener('mousemove', onMouseMove)
    })
  }

  // --------------------------------------------------------------------------
  // Engine B: 3D 洛伦兹奇异吸引子全息舱
  // --------------------------------------------------------------------------
  if (lorenzCanvas.value) {
    const canvas = lorenzCanvas.value
    const ctx = canvas.getContext('2d')
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    let w = 0, h = 0

    const resize = () => {
      const rect = canvas.parentElement.getBoundingClientRect()
      w = rect.width
      h = rect.height
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const sigma = 10, rho = 28, beta = 8 / 3, dt = 0.0065
    let x = 0.1, y = 0, z = 0
    const points = []
    const MAX_POINTS = 1650
    for (let i = 0; i < 950; i++) {
      const dx = sigma * (y - x)
      const dy = x * (rho - z) - y
      const dz = x * y - beta * z
      x += dx * dt; y += dy * dt; z += dz * dt
      points.push({ x, y, z })
    }

    let angleY = 0.5, angleX = 0.28, zoom = 7.4
    let dragging = false, lastX = 0, lastY = 0

    const onDown = (e) => { dragging = true; lastX = e.clientX; lastY = e.clientY }
    const onUp = () => { dragging = false }
    const onMove = (e) => {
      if (!dragging) return
      angleY += (e.clientX - lastX) * 0.008
      angleX += (e.clientY - lastY) * 0.008
      lastX = e.clientX; lastY = e.clientY
    }
    const onWheel = (e) => {
      e.preventDefault()
      zoom = Math.max(4, Math.min(13, zoom - e.deltaY * 0.004))
    }

    canvas.addEventListener('mousedown', onDown)
    window.addEventListener('mouseup', onUp)
    window.addEventListener('mousemove', onMove)
    canvas.addEventListener('wheel', onWheel, { passive: false })

    let rafId = 0
    const step = () => {
      for (let k = 0; k < 4; k++) {
        const dx = sigma * (y - x)
        const dy = x * (rho - z) - y
        const dz = x * y - beta * z
        x += dx * dt; y += dy * dt; z += dz * dt
        points.push({ x, y, z })
        if (points.length > MAX_POINTS) points.shift()
      }
      if (!dragging) angleY += 0.0055

      ctx.clearRect(0, 0, w, h)
      ctx.save()
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.08)'
      ctx.lineWidth = 1
      ctx.beginPath()
      ctx.arc(w / 2, h / 2, Math.min(w, h) * 0.38, 0, Math.PI * 2)
      ctx.stroke()
      ctx.restore()

      const cosY = Math.cos(angleY), sinY = Math.sin(angleY)
      const cosX = Math.cos(angleX), sinX = Math.sin(angleX)
      const proj = (p) => {
        const pz = p.z - 25
        const x1 = p.x * cosY - pz * sinY
        const z1 = p.x * sinY + pz * cosY
        const y2 = p.y * cosX - z1 * sinX
        const z2 = p.y * sinX + z1 * cosX
        const persp = 260 / (260 + z2 * 2.2)
        return { sx: w / 2 + x1 * zoom * persp, sy: h / 2 + y2 * zoom * persp }
      }

      ctx.lineWidth = 1.65
      ctx.lineCap = 'round'
      for (let i = 1; i < points.length; i++) {
        const a = proj(points[i - 1])
        const b = proj(points[i])
        const ratio = i / points.length
        ctx.strokeStyle = `hsla(${195 + ratio * 145}, 92%, 66%, ${ratio * 0.92})`
        ctx.beginPath()
        ctx.moveTo(a.sx, a.sy)
        ctx.lineTo(b.sx, b.sy)
        ctx.stroke()
      }

      const head = proj(points[points.length - 1])
      const grad = ctx.createRadialGradient(head.sx, head.sy, 0, head.sx, head.sy, 16)
      grad.addColorStop(0, 'rgba(255,255,255,1)')
      grad.addColorStop(0.35, 'rgba(244,114,182,0.85)')
      grad.addColorStop(1, 'rgba(56,189,248,0)')
      ctx.fillStyle = grad
      ctx.beginPath()
      ctx.arc(head.sx, head.sy, 16, 0, Math.PI * 2)
      ctx.fill()

      rafId = requestAnimationFrame(step)
    }
    rafId = requestAnimationFrame(step)

    cleanups.push(() => {
      cancelAnimationFrame(rafId)
      window.removeEventListener('resize', resize)
      canvas.removeEventListener('mousedown', onDown)
      window.removeEventListener('mouseup', onUp)
      window.removeEventListener('mousemove', onMove)
      canvas.removeEventListener('wheel', onWheel)
    })
  }

  // --------------------------------------------------------------------------
  // Engine C: LAB 01 — RK4 四阶龙格-库塔多体引力引擎
  // --------------------------------------------------------------------------
  if (nbodyCanvas.value) {
    const canvas = nbodyCanvas.value
    const ctx = canvas.getContext('2d')
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    let w = 0, h = 0

    const resize = () => {
      const rect = canvas.parentElement.getBoundingClientRect()
      w = rect.width
      h = rect.height
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const STAR_COLORS = ['#38bdf8', '#f472b6', '#34d399', '#facc15', '#c084fc', '#fb923c']
    const SOFTENING = 0.008
    let bodies = []
    let simTime = 0
    let initialEnergy = null

    const getScale = () => Math.min(w, h) * 0.28
    const worldToScreen = (wx, wy) => ({ x: w / 2 + wx * getScale(), y: h / 2 - wy * getScale() })
    const screenToWorld = (sx, sy) => ({ x: (sx - w / 2) / getScale(), y: -(sy - h / 2) / getScale() })

    const makeBody = (x, y, vx, vy, m, color) => ({
      x, y, vx, vy, m,
      color: color || STAR_COLORS[bodies.length % STAR_COLORS.length],
      trail: [],
    })

    const computeEnergy = (list) => {
      const G = Number(nbG.value)
      let K = 0, U = 0
      for (let i = 0; i < list.length; i++) {
        const b = list[i]
        K += 0.5 * b.m * (b.vx * b.vx + b.vy * b.vy)
        for (let j = i + 1; j < list.length; j++) {
          const dx = list[j].x - b.x
          const dy = list[j].y - b.y
          U -= (G * b.m * list[j].m) / Math.sqrt(dx * dx + dy * dy + SOFTENING)
        }
      }
      return K + U
    }

    const loadPreset = (name) => {
      simTime = 0
      bodies = []
      if (name === 'figure8') {
        bodies.push(makeBody(-0.97000436, 0.24308753, 0.466203685, 0.43236573, 1, '#38bdf8'))
        bodies.push(makeBody(0.97000436, -0.24308753, 0.466203685, 0.43236573, 1, '#f472b6'))
        bodies.push(makeBody(0, 0, -0.93240737, -0.86473146, 1, '#34d399'))
      } else if (name === 'chaos') {
        bodies.push(makeBody(-0.85, 0.25, 0.22, 0.55, 1.25, '#38bdf8'))
        bodies.push(makeBody(0.88, -0.18, -0.18, -0.42, 1.0, '#f472b6'))
        bodies.push(makeBody(0.05, -0.68, -0.05, 0.28, 0.95, '#facc15'))
      } else if (name === 'binary') {
        bodies.push(makeBody(-0.45, 0, 0, -0.78, 1.6, '#38bdf8'))
        bodies.push(makeBody(0.45, 0, 0, 0.78, 1.6, '#f472b6'))
        bodies.push(makeBody(-1.65, 0.95, 0.92, -0.22, 0.25, '#34d399'))
        bodies.push(makeBody(1.55, -0.88, -0.88, 0.32, 0.2, '#c084fc'))
      } else if (name === 'lagrange') {
        const R = 1.05, speed = 0.72
        for (let k = 0; k < 3; k++) {
          const ang = (k * 2 * Math.PI) / 3
          bodies.push(makeBody(Math.cos(ang) * R, Math.sin(ang) * R, -Math.sin(ang) * speed, Math.cos(ang) * speed, 1.0, STAR_COLORS[k]))
        }
      }
      initialEnergy = computeEnergy(bodies)
    }

    loadNBodyPresetFn = loadPreset
    clearNBodyFn = () => { bodies = []; simTime = 0; initialEnergy = 0 }
    loadPreset('figure8')

    const computeAcc = (state) => {
      const G = Number(nbG.value)
      const n = state.length
      const ax = new Float64Array(n)
      const ay = new Float64Array(n)
      for (let i = 0; i < n; i++) {
        for (let j = i + 1; j < n; j++) {
          const dx = state[j].x - state[i].x
          const dy = state[j].y - state[i].y
          const distSq = dx * dx + dy * dy + SOFTENING
          const invDist3 = G / (distSq * Math.sqrt(distSq))
          ax[i] += dx * invDist3 * state[j].m
          ay[i] += dy * invDist3 * state[j].m
          ax[j] -= dx * invDist3 * state[i].m
          ay[j] -= dy * invDist3 * state[i].m
        }
      }
      return { ax, ay }
    }

    const rk4Step = (dt) => {
      const n = bodies.length
      if (!n) return
      const s0 = bodies.map((b) => ({ x: b.x, y: b.y, vx: b.vx, vy: b.vy, m: b.m }))
      const a1 = computeAcc(s0)
      const s1 = s0.map((b, i) => ({ x: b.x + 0.5 * dt * b.vx, y: b.y + 0.5 * dt * b.vy, vx: b.vx + 0.5 * dt * a1.ax[i], vy: b.vy + 0.5 * dt * a1.ay[i], m: b.m }))
      const a2 = computeAcc(s1)
      const s2 = s0.map((b, i) => ({ x: b.x + 0.5 * dt * s1[i].vx, y: b.y + 0.5 * dt * s1[i].vy, vx: b.vx + 0.5 * dt * a2.ax[i], vy: b.vy + 0.5 * dt * a2.ay[i], m: b.m }))
      const a3 = computeAcc(s2)
      const s3 = s0.map((b, i) => ({ x: b.x + dt * s2[i].vx, y: b.y + dt * s2[i].vy, vx: b.vx + dt * a3.ax[i], vy: b.vy + dt * a3.ay[i], m: b.m }))
      const a4 = computeAcc(s3)

      for (let i = 0; i < n; i++) {
        bodies[i].x += (dt / 6) * (s0[i].vx + 2 * s1[i].vx + 2 * s2[i].vx + s3[i].vx)
        bodies[i].y += (dt / 6) * (s0[i].vy + 2 * s1[i].vy + 2 * s2[i].vy + s3[i].vy)
        bodies[i].vx += (dt / 6) * (a1.ax[i] + 2 * a2.ax[i] + 2 * a3.ax[i] + a4.ax[i])
        bodies[i].vy += (dt / 6) * (a1.ay[i] + 2 * a2.ay[i] + 2 * a3.ay[i] + a4.ay[i])
        bodies[i].trail.push({ x: bodies[i].x, y: bodies[i].y })
        if (bodies[i].trail.length > 260) bodies[i].trail.shift()
      }
      simTime += dt
    }

    let slingshot = null
    const onDown = (e) => {
      const rect = canvas.getBoundingClientRect()
      const sx = e.clientX - rect.left
      const sy = e.clientY - rect.top
      slingshot = { startX: sx, startY: sy, curX: sx, curY: sy }
    }
    const onMove = (e) => {
      if (!slingshot) return
      const rect = canvas.getBoundingClientRect()
      slingshot.curX = e.clientX - rect.left
      slingshot.curY = e.clientY - rect.top
    }
    const onUp = () => {
      if (!slingshot) return
      const pos = screenToWorld(slingshot.startX, slingshot.startY)
      const vx = (slingshot.startX - slingshot.curX) * 0.0085
      const vy = -(slingshot.startY - slingshot.curY) * 0.0085
      bodies.push(makeBody(pos.x, pos.y, vx, vy, Number(nbMass.value)))
      initialEnergy = computeEnergy(bodies)
      playChime(520 + Math.random() * 260)
      slingshot = null
    }

    canvas.addEventListener('mousedown', onDown)
    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)

    let rafId = 0
    let frameTick = 0
    const render = () => {
      if (nbRunning.value) {
        const substeps = 6
        const dt = (0.012 * Number(nbSpeed.value)) / substeps
        for (let s = 0; s < substeps; s++) rk4Step(dt)
      }

      ctx.fillStyle = '#040711'
      ctx.fillRect(0, 0, w, h)

      ctx.strokeStyle = 'rgba(56, 189, 248, 0.055)'
      ctx.lineWidth = 1
      ctx.beginPath()
      for (let gx = (w / 2) % 48; gx < w; gx += 48) { ctx.moveTo(gx, 0); ctx.lineTo(gx, h) }
      for (let gy = (h / 2) % 48; gy < h; gy += 48) { ctx.moveTo(0, gy); ctx.lineTo(w, gy) }
      ctx.stroke()

      if (nbTrails.value) {
        for (const b of bodies) {
          if (b.trail.length < 2) continue
          ctx.lineCap = 'round'
          for (let i = 1; i < b.trail.length; i++) {
            const p0 = worldToScreen(b.trail[i - 1].x, b.trail[i - 1].y)
            const p1 = worldToScreen(b.trail[i].x, b.trail[i].y)
            const ratio = i / b.trail.length
            ctx.strokeStyle = b.color
            ctx.globalAlpha = ratio * 0.78
            ctx.lineWidth = 1 + ratio * 2.5
            ctx.beginPath()
            ctx.moveTo(p0.x, p0.y)
            ctx.lineTo(p1.x, p1.y)
            ctx.stroke()
          }
        }
        ctx.globalAlpha = 1
      }

      for (const b of bodies) {
        const pos = worldToScreen(b.x, b.y)
        const coreR = Math.max(4.5, Math.min(14, 5.5 * Math.cbrt(b.m)))
        const haloR = coreR * 4.4
        const grad = ctx.createRadialGradient(pos.x, pos.y, 0, pos.x, pos.y, haloR)
        grad.addColorStop(0, '#ffffff')
        grad.addColorStop(0.24, b.color)
        grad.addColorStop(1, 'rgba(0,0,0,0)')
        ctx.fillStyle = grad
        ctx.beginPath()
        ctx.arc(pos.x, pos.y, haloR, 0, Math.PI * 2)
        ctx.fill()
      }

      if (slingshot) {
        const dx = slingshot.startX - slingshot.curX
        const dy = slingshot.startY - slingshot.curY
        ctx.strokeStyle = '#34d399'
        ctx.lineWidth = 2
        ctx.setLineDash([6, 4])
        ctx.beginPath()
        ctx.moveTo(slingshot.startX, slingshot.startY)
        ctx.lineTo(slingshot.startX + dx, slingshot.startY + dy)
        ctx.stroke()
        ctx.setLineDash([])
        ctx.fillStyle = '#fff'
        ctx.beginPath()
        ctx.arc(slingshot.startX, slingshot.startY, 6 * Math.cbrt(Number(nbMass.value)), 0, Math.PI * 2)
        ctx.fill()
      }

      frameTick++
      if (frameTick % 4 === 0) {
        nbTime.value = `${simTime.toFixed(3)} s`
        nbCount.value = bodies.length
        const curE = computeEnergy(bodies)
        nbEnergy.value = curE.toFixed(4)
        if (initialEnergy && Math.abs(initialEnergy) > 1e-6) {
          nbDrift.value = `${(Math.abs((curE - initialEnergy) / initialEnergy) * 100).toFixed(3)}%`
        } else {
          nbDrift.value = '0.000%'
        }
      }

      rafId = requestAnimationFrame(render)
    }
    rafId = requestAnimationFrame(render)

    cleanups.push(() => {
      cancelAnimationFrame(rafId)
      window.removeEventListener('resize', resize)
      canvas.removeEventListener('mousedown', onDown)
      window.removeEventListener('mousemove', onMove)
      window.removeEventListener('mouseup', onUp)
    })
  }

  // --------------------------------------------------------------------------
  // Engine D: LAB 02 — 卷曲噪声流体光丝画布
  // --------------------------------------------------------------------------
  if (flowCanvas.value) {
    const canvas = flowCanvas.value
    const ctx = canvas.getContext('2d')
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    let w = 0, h = 0

    const createNoise2D = (seed) => {
      const perm = new Uint8Array(512)
      const p = new Uint8Array(256)
      for (let i = 0; i < 256; i++) p[i] = i
      let s = seed || 1337
      for (let i = 255; i > 0; i--) {
        s = (s * 16807) % 2147483647
        const j = s % (i + 1)
        const tmp = p[i]; p[i] = p[j]; p[j] = tmp
      }
      for (let i = 0; i < 512; i++) perm[i] = p[i & 255]
      const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10)
      const lerp = (a, b, t) => a + t * (b - a)
      const grad = (hash, x, y) => {
        const hh = hash & 7
        const u = hh < 4 ? x : y
        const v = hh < 4 ? y : x
        return (hh & 1 ? -u : u) + (hh & 2 ? -2.0 * v : 2.0 * v)
      }
      return (x, y) => {
        const X = Math.floor(x) & 255, Y = Math.floor(y) & 255
        const xf = x - Math.floor(x), yf = y - Math.floor(y)
        const u = fade(xf), v = fade(yf)
        const aa = perm[perm[X] + Y], ab = perm[perm[X] + Y + 1]
        const ba = perm[perm[X + 1] + Y], bb = perm[perm[X + 1] + Y + 1]
        return lerp(
          lerp(grad(aa, xf, yf), grad(ba, xf - 1, yf), u),
          lerp(grad(ab, xf, yf - 1), grad(bb, xf - 1, yf - 1), u),
          v
        )
      }
    }

    const resize = () => {
      const rect = canvas.parentElement.getBoundingClientRect()
      w = rect.width
      h = rect.height
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.fillStyle = '#03050b'
      ctx.fillRect(0, 0, w, h)
    }
    resize()
    window.addEventListener('resize', resize)

    const PALETTES = {
      cyberRose: ['#f472b6', '#c084fc', '#38bdf8', '#fb7185', '#fff1f2'],
      emeraldAbyss: ['#34d399', '#10b981', '#22d3ee', '#a3e635', '#ecfdf5'],
      solarPlasma: ['#f97316', '#facc15', '#fb7185', '#ef4444', '#fef08a'],
      astralCyan: ['#38bdf8', '#818cf8', '#2dd4bf', '#e0f2fe', '#c084fc'],
    }

    let noise2D = createNoise2D(2026)
    let zOff = 0
    const PARTICLE_COUNT = 2600
    const spawnParticle = () => {
      const colors = PALETTES[flPalette.value]
      const px = Math.random() * w
      const py = Math.random() * h
      return {
        x: px, y: py, px, py,
        life: Math.random() * 140 + 40,
        color: colors[Math.floor(Math.random() * colors.length)],
        speedMul: 0.7 + Math.random() * 0.75,
      }
    }
    const particles = Array.from({ length: PARTICLE_COUNT }, spawnParticle)

    updateFlowPaletteFn = (pal) => {
      const colors = PALETTES[pal]
      particles.forEach((p) => { p.color = colors[Math.floor(Math.random() * colors.length)] })
    }
    reseedFlowFn = () => {
      noise2D = createNoise2D(Math.floor(Math.random() * 99999))
      ctx.fillStyle = '#03050b'
      ctx.fillRect(0, 0, w, h)
    }
    clearFlowFn = () => {
      ctx.fillStyle = '#03050b'
      ctx.fillRect(0, 0, w, h)
    }
    exportFlowFn = () => {
      const link = document.createElement('a')
      link.download = `aetherium-flow-${Date.now()}.png`
      link.href = canvas.toDataURL('image/png')
      link.click()
    }

    const pointer = { x: -999, y: -999, active: false, down: false }
    const onMove = (e) => {
      const rect = canvas.getBoundingClientRect()
      pointer.x = e.clientX - rect.left
      pointer.y = e.clientY - rect.top
      pointer.active = true
    }
    const onLeave = () => { pointer.active = false; pointer.down = false }
    const onDown = () => { pointer.down = true }
    const onUp = () => { pointer.down = false }

    canvas.addEventListener('mousemove', onMove)
    canvas.addEventListener('mouseleave', onLeave)
    canvas.addEventListener('mousedown', onDown)
    window.addEventListener('mouseup', onUp)

    let rafId = 0
    const animate = () => {
      const scale = Number(flScale.value)
      const speed = Number(flSpeed.value)
      ctx.fillStyle = `rgba(3, 5, 11, ${Number(flFade.value)})`
      ctx.fillRect(0, 0, w, h)

      zOff += 0.0022
      ctx.lineWidth = 1.05

      for (let i = 0; i < PARTICLE_COUNT; i++) {
        const p = particles[i]
        p.px = p.x; p.py = p.y
        const angle = noise2D(p.x * scale + zOff, p.y * scale - zOff) * Math.PI * 3.2
        let vx = Math.cos(angle) * speed * p.speedMul
        let vy = Math.sin(angle) * speed * p.speedMul

        if (pointer.active) {
          const dx = pointer.x - p.x
          const dy = pointer.y - p.y
          const distSq = dx * dx + dy * dy
          const radius = pointer.down ? 240 : 150
          if (distSq < radius * radius && distSq > 4) {
            const dist = Math.sqrt(distSq)
            const force = (1 - dist / radius) * (pointer.down ? 5.2 : 2.6)
            vx += (-dy / dist) * force + (dx / dist) * (pointer.down ? 1.8 : 0.4)
            vy += (dx / dist) * force + (dy / dist) * (pointer.down ? 1.8 : 0.4)
          }
        }

        p.x += vx; p.y += vy; p.life--
        if (p.x < 0 || p.x > w || p.y < 0 || p.y > h || p.life <= 0) {
          const fresh = spawnParticle()
          p.x = fresh.x; p.y = fresh.y; p.px = fresh.x; p.py = fresh.y
          p.life = fresh.life; p.color = fresh.color
          continue
        }

        ctx.strokeStyle = p.color
        ctx.globalAlpha = 0.62
        ctx.beginPath()
        ctx.moveTo(p.px, p.py)
        ctx.lineTo(p.x, p.y)
        ctx.stroke()
      }
      ctx.globalAlpha = 1
      rafId = requestAnimationFrame(animate)
    }
    rafId = requestAnimationFrame(animate)

    cleanups.push(() => {
      cancelAnimationFrame(rafId)
      window.removeEventListener('resize', resize)
      canvas.removeEventListener('mousemove', onMove)
      canvas.removeEventListener('mouseleave', onLeave)
      canvas.removeEventListener('mousedown', onDown)
      window.removeEventListener('mouseup', onUp)
    })
  }
})

onUnmounted(() => {
  cleanups.forEach((fn) => fn())
  stopAmbientDrone(true)
  if (audioCtx) {
    try { audioCtx.close() } catch (_) {}
    audioCtx = null
  }
})
</script>

<template>
  <div class="aetherium-root" :data-theme="currentTheme">
    <!-- 专属 3D 星系背景层（仅在本页生效，离开自动销毁） -->
    <div class="bg-stage" aria-hidden="true">
      <canvas ref="galaxyCanvas" class="galaxy-canvas"></canvas>
      <div class="ambient-noise"></div>
      <div class="ambient-vignette"></div>
    </div>

    <div class="aetherium-main">
      <!-- 顶部轻量化实验室控制台（不与 VitePress 导航栏冲突） -->
      <div class="container">
        <div class="sub-hud">
          <div class="sub-hud-links">
            <button class="hud-link" @click="scrollToSection('ae-hero')">01 // 洛伦兹全息舱</button>
            <button class="hud-link" @click="scrollToSection('ae-nbody')">02 // 混沌星轨</button>
            <button class="hud-link" @click="scrollToSection('ae-flow')">03 // 流体画布</button>
          </div>
          <div class="sub-hud-controls">
            <button class="hud-pill" @click="cycleTheme" title="切换视觉光谱主题">
              <span class="theme-swatch"></span>
              <span>{{ themeLabel }}</span>
            </button>
            <button class="hud-pill audio-toggle" :class="{ playing: audioEnabled }" @click="toggleAudio" title="切换深空合成器氛围音效">
              <span class="eq-bars"><i></i><i></i><i></i><i></i></span>
              <span>{{ audioEnabled ? 'SFX ON' : 'SFX OFF' }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- SECTION 1: HERO + 3D LORENZ ATTRACTOR -->
      <section class="ae-section hero-section" id="ae-hero">
        <div class="container hero-grid">
          <div class="hero-copy">
            <div class="eyebrow-tag">
              <span class="pulse-dot"></span>
              <span>COMPUTATIONAL AESTHETICS &amp; CHAOS LAB</span>
            </div>

            <h1 class="hero-title">
              <span class="scramble-text gradient-text">{{ scrambleDisplay }}</span>
              <span class="hero-title-sub">在冰冷的矩阵与微积分中<br />构筑唯美的数字宇宙</span>
            </h1>

            <p class="hero-desc">
              实时积分的四阶龙格-库塔三体星轨、可交互的卷曲噪声流体画布、三维洛伦兹奇异吸引子，以及 Web Audio 实时声场。
            </p>

            <div class="hero-cta-row">
              <button class="prism-btn" @click="scrollToSection('ae-nbody')">
                <span class="prism-btn-bg"></span>
                <span class="prism-btn-inner">
                  <span>启动混沌星轨实验室</span>
                  <span>→</span>
                </span>
              </button>
              <button class="ghost-btn" @click="triggerHyperdrive">
                <span>⚡ 触发曲率跃迁 (Hyperdrive)</span>
              </button>
            </div>

            <div class="telemetry-strip">
              <div class="metric-box">
                <span class="metric-label">RENDER ENGINE</span>
                <span class="metric-value">{{ hudFps }}</span>
              </div>
              <div class="metric-box">
                <span class="metric-label">STARFIELD NODES</span>
                <span class="metric-value">1,500</span>
              </div>
              <div class="metric-box">
                <span class="metric-label">GRAVITY WELL</span>
                <span class="metric-value">{{ hudMouse }}</span>
              </div>
              <div class="metric-box">
                <span class="metric-label">ATTRACTOR</span>
                <span class="metric-value">σ=10 ρ=28 β=8/3</span>
              </div>
            </div>
          </div>

          <!-- 3D 洛伦兹全息舱 -->
          <div class="hero-visual">
            <div
              class="holo-deck tilt-card"
              @mousemove="(e) => handleCardMove(e, true)"
              @mouseleave="(e) => handleCardLeave(e, true)"
            >
              <div class="spotlight-border"></div>
              <div class="holo-header">
                <span class="holo-tag">LIVE 3D // LORENZ ATTRACTOR</span>
                <span class="holo-status"><i class="pulse-dot"></i> REALTIME ODE</span>
              </div>
              <div class="holo-canvas-wrap">
                <canvas ref="lorenzCanvas" class="full-canvas"></canvas>
                <div class="holo-overlay-hint">拖动旋转三维混沌相空间 · 滚轮缩放</div>
              </div>
              <div class="holo-footer">
                <code>dx/dt = σ(y - x) &nbsp;|&nbsp; dy/dt = x(ρ - z) - y &nbsp;|&nbsp; dz/dt = xy - βz</code>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 2: LAB 01 — RK4 N-BODY SIMULATOR -->
      <section class="ae-section" id="ae-nbody">
        <div class="container">
          <div class="section-head">
            <div class="section-index">LAB 01 // GRAVITATIONAL DYNAMICS</div>
            <h2 class="section-title">四阶龙格-库塔 <span class="gradient-text">混沌星轨实验室</span></h2>
            <p class="section-lead">
              基于经典 <strong>RK4 数值积分器</strong> 实时求解牛顿万有引力多体方程。内置陈氏-蒙哥马利精确 8 字形周期解，支持在画布上<strong>按住拖拽弹射全新恒星</strong>。
            </p>
          </div>

          <div class="lab-shell" @mousemove="(e) => handleCardMove(e, false)">
            <div class="spotlight-border"></div>
            <div class="lab-toolbar">
              <div class="btn-group">
                <button class="chip-btn" :class="{ active: nbPreset === 'figure8' }" @click="selectNBodyPreset('figure8')">∞ 8字形周期解</button>
                <button class="chip-btn" :class="{ active: nbPreset === 'chaos' }" @click="selectNBodyPreset('chaos')">✦ 混沌三体</button>
                <button class="chip-btn" :class="{ active: nbPreset === 'binary' }" @click="selectNBodyPreset('binary')">◎ 双星与流浪星</button>
                <button class="chip-btn" :class="{ active: nbPreset === 'lagrange' }" @click="selectNBodyPreset('lagrange')">△ 拉格朗日共振</button>
              </div>
              <div class="btn-group">
                <button class="icon-btn" @click="nbRunning = !nbRunning">{{ nbRunning ? '⏸ 暂停' : '▶ 继续' }}</button>
                <button class="icon-btn" @click="nbTrails = !nbTrails">{{ nbTrails ? '✨ 尾迹: 开' : '✨ 尾迹: 关' }}</button>
                <button class="icon-btn" @click="selectNBodyPreset(nbPreset)">↺ 重置</button>
                <button class="icon-btn danger" @click="clearNBodyFn && clearNBodyFn()">✕ 清空</button>
              </div>
            </div>

            <div class="lab-viewport">
              <canvas ref="nbodyCanvas" class="full-canvas"></canvas>
              <div class="canvas-hud top-left">
                <div class="hud-row"><span>SIM TIME</span><strong>{{ nbTime }}</strong></div>
                <div class="hud-row"><span>BODIES (N)</span><strong>{{ nbCount }}</strong></div>
                <div class="hud-row"><span>TOTAL ENERGY</span><strong>{{ nbEnergy }}</strong></div>
                <div class="hud-row"><span>DRIFT ΔE</span><strong>{{ nbDrift }}</strong></div>
              </div>
              <div class="canvas-hud bottom-left">
                <span class="hint-pill">💡 在画布任意位置按住并拖动，即可向引力场弹射一颗新恒星</span>
              </div>
            </div>

            <div class="lab-sliders">
              <label class="slider-control">
                <span>时间流速 (Time Scale) <strong>{{ Number(nbSpeed).toFixed(1) }}x</strong></span>
                <input type="range" v-model="nbSpeed" min="0.1" max="3.0" step="0.1" />
              </label>
              <label class="slider-control">
                <span>引力常数 (Gravity G) <strong>{{ Number(nbG).toFixed(2) }}</strong></span>
                <input type="range" v-model="nbG" min="0.2" max="2.5" step="0.05" />
              </label>
              <label class="slider-control">
                <span>新恒星质量 (Spawn Mass) <strong>{{ Number(nbMass).toFixed(1) }} M☉</strong></span>
                <input type="range" v-model="nbMass" min="0.3" max="3.5" step="0.1" />
              </label>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 3: LAB 02 — CURL-NOISE FLOW FIELD -->
      <section class="ae-section" id="ae-flow">
        <div class="container">
          <div class="section-head">
            <div class="section-index">LAB 02 // GENERATIVE VECTOR FIELDS</div>
            <h2 class="section-title">卷曲噪声 <span class="gradient-text">流体光丝画布</span></h2>
            <p class="section-lead">
              2,600 束发光粒子在二维梯度噪声向量场中自由平流。移动光标扰动流体漩涡，切换光谱色板，并可一键将此刻画面<strong>导出为高清 PNG 壁纸</strong>。
            </p>
          </div>

          <div class="lab-shell" @mousemove="(e) => handleCardMove(e, false)">
            <div class="spotlight-border"></div>
            <div class="lab-toolbar">
              <div class="btn-group">
                <button class="chip-btn" :class="{ active: flPalette === 'cyberRose' }" @click="selectFlowPalette('cyberRose')">🌸 绯红霓虹</button>
                <button class="chip-btn" :class="{ active: flPalette === 'emeraldAbyss' }" @click="selectFlowPalette('emeraldAbyss')">🌿 翡翠深渊</button>
                <button class="chip-btn" :class="{ active: flPalette === 'solarPlasma' }" @click="selectFlowPalette('solarPlasma')">🔥 恒星日冕</button>
                <button class="chip-btn" :class="{ active: flPalette === 'astralCyan' }" @click="selectFlowPalette('astralCyan')">💠 苍穹星尘</button>
              </div>
              <div class="btn-group">
                <button class="icon-btn" @click="reseedFlowFn && reseedFlowFn()">🎲 重塑力场</button>
                <button class="icon-btn" @click="clearFlowFn && clearFlowFn()">🧹 擦拭画布</button>
                <button class="icon-btn accent" @click="exportFlowFn && exportFlowFn()">⬇ 导出高清 PNG</button>
              </div>
            </div>

            <div class="lab-viewport flow-viewport">
              <canvas ref="flowCanvas" class="full-canvas"></canvas>
              <div class="canvas-hud bottom-left">
                <span class="hint-pill">🌀 移动鼠标扰动流场，按住左键激发强引力漩涡</span>
              </div>
            </div>

            <div class="lab-sliders">
              <label class="slider-control">
                <span>湍流频率 (Noise Scale) <strong>{{ Number(flScale).toFixed(4) }}</strong></span>
                <input type="range" v-model="flScale" min="0.0015" max="0.012" step="0.0005" />
              </label>
              <label class="slider-control">
                <span>平流速度 (Flow Speed) <strong>{{ Number(flSpeed).toFixed(1) }}</strong></span>
                <input type="range" v-model="flSpeed" min="0.5" max="4.0" step="0.1" />
              </label>
              <label class="slider-control">
                <span>余晖衰减 (Trail Fade) <strong>{{ Number(flFade).toFixed(3) }}</strong></span>
                <input type="range" v-model="flFade" min="0.01" max="0.15" step="0.005" />
              </label>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 4: OBSERVATORY MANIFESTO -->
      <section class="ae-section manifesto-section">
        <div class="container">
          <div class="manifesto-card" @mousemove="(e) => handleCardMove(e, false)">
            <div class="spotlight-border"></div>
            <div class="manifesto-badge">OBSERVATORY MANIFESTO // 观测站宣言</div>
            <blockquote class="manifesto-quote">{{ QUOTES[quoteIdx] }}</blockquote>
            <p class="manifesto-sub">
              Pure HTML5 Canvas · RK4 ODE Physics · Procedural Curl-Noise · Web Audio API
            </p>
            <div class="manifesto-actions">
              <button class="ghost-btn" @click="cycleQuote">✦ 切换观测箴言</button>
              <button class="ghost-btn" @click="triggerHyperdrive">⚡ 再次跃迁</button>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
/* ==========================================================================
   严格局部作用域变量（完全隔离，不影响 VitePress 其他页面）
   ========================================================================== */
.aetherium-root,
.aetherium-root[data-theme='obsidian'] {
  --bg-void: #05070e;
  --bg-surface: rgba(12, 17, 30, 0.74);
  --border-subtle: rgba(255, 255, 255, 0.1);
  --border-strong: rgba(255, 255, 255, 0.2);
  --text-primary: #f1f5f9;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --accent-1: #38bdf8;
  --accent-2: #f472b6;
  --accent-3: #34d399;
  --accent-glow: rgba(56, 189, 248, 0.35);
  --gradient-brand: linear-gradient(120deg, #f8fafc 0%, #38bdf8 38%, #f472b6 72%, #34d399 100%);
  --swatch-color: linear-gradient(135deg, #38bdf8, #f472b6);
  --font-display: "Cinzel", "Noto Serif SC", Georgia, serif;
  --font-mono: "JetBrains Mono", "Fira Code", Consolas, monospace;
  --shadow-deep: 0 24px 70px rgba(0, 0, 0, 0.55);

  position: relative;
  min-height: 100vh;
  color: var(--text-primary);
  line-height: 1.65;
  overflow-x: clip;
}

.aetherium-root[data-theme='sakura'] {
  --bg-void: #0b0611;
  --bg-surface: rgba(24, 13, 34, 0.76);
  --accent-1: #fb7185;
  --accent-2: #c084fc;
  --accent-3: #fde047;
  --accent-glow: rgba(251, 113, 133, 0.38);
  --gradient-brand: linear-gradient(120deg, #fff1f2 0%, #fda4af 35%, #c084fc 70%, #fde047 100%);
  --swatch-color: linear-gradient(135deg, #fb7185, #c084fc);
}

.aetherium-root[data-theme='emerald'] {
  --bg-void: #030a08;
  --bg-surface: rgba(7, 22, 18, 0.78);
  --accent-1: #34d399;
  --accent-2: #22d3ee;
  --accent-3: #a3e635;
  --accent-glow: rgba(52, 211, 153, 0.36);
  --gradient-brand: linear-gradient(120deg, #ecfdf5 0%, #34d399 42%, #22d3ee 75%, #a3e635 100%);
  --swatch-color: linear-gradient(135deg, #34d399, #22d3ee);
}

/* 专属背景星系舞台 */
.bg-stage {
  position: fixed;
  inset: 0;
  z-index: 0;
  background: var(--bg-void);
  pointer-events: none;
}

.galaxy-canvas {
  width: 100%;
  height: 100%;
  display: block;
}

.ambient-noise {
  position: absolute;
  inset: 0;
  opacity: 0.035;
  background-image: radial-gradient(rgba(255, 255, 255, 0.8) 0.5px, transparent 0.5px);
  background-size: 3px 3px;
}

.ambient-vignette {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 20% 20%, rgba(56, 189, 248, 0.08), transparent 45%),
    radial-gradient(circle at 80% 75%, rgba(244, 114, 182, 0.08), transparent 45%),
    radial-gradient(ellipse at center, transparent 45%, rgba(3, 5, 11, 0.78) 100%);
}

.aetherium-main {
  position: relative;
  z-index: 1;
  padding-top: 1.5rem;
  padding-bottom: 4rem;
}

.container {
  width: min(1220px, calc(100vw - 2.5rem));
  margin: 0 auto;
}

/* 顶部控制台胶囊条 */
.sub-hud {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
  padding: 0.6rem 1rem;
  border-radius: 999px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  backdrop-filter: blur(18px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
  margin-bottom: 1.5rem;
}

.sub-hud-links,
.sub-hud-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.hud-link {
  padding: 0.4rem 0.85rem;
  border: none;
  border-radius: 999px;
  background: transparent;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 0.76rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.hud-link:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.08);
}

.hud-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.4rem 0.85rem;
  border-radius: 999px;
  border: 1px solid var(--border-subtle);
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.hud-pill:hover {
  border-color: var(--accent-1);
  background: rgba(255, 255, 255, 0.1);
}

.theme-swatch {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--swatch-color);
  box-shadow: 0 0 8px var(--accent-1);
}

.eq-bars {
  display: inline-flex;
  align-items: flex-end;
  gap: 2px;
  height: 12px;
}

.eq-bars i {
  display: block;
  width: 2px;
  height: 4px;
  border-radius: 2px;
  background: var(--text-muted);
}

.audio-toggle.playing .eq-bars i {
  background: var(--accent-3);
  animation: eqBounce 0.9s ease-in-out infinite alternate;
}
.audio-toggle.playing .eq-bars i:nth-child(2) { animation-delay: 0.18s; }
.audio-toggle.playing .eq-bars i:nth-child(3) { animation-delay: 0.36s; }
.audio-toggle.playing .eq-bars i:nth-child(4) { animation-delay: 0.52s; }

@keyframes eqBounce {
  0% { height: 3px; }
  100% { height: 12px; }
}

/* 通用排版与特效 */
.ae-section {
  padding: 3.5rem 0;
}

.pulse-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent-3);
  box-shadow: 0 0 10px var(--accent-3);
  animation: pulseDot 2s ease-in-out infinite;
}

@keyframes pulseDot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.45; transform: scale(0.75); }
}

.gradient-text {
  background: var(--gradient-brand);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.spotlight-border {
  position: absolute;
  inset: 0;
  border-radius: inherit;
  padding: 1px;
  pointer-events: none;
  background: radial-gradient(420px circle at var(--mx, 50%) var(--my, 50%), rgba(255, 255, 255, 0.35), transparent 60%);
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  opacity: 0;
  transition: opacity 0.35s ease;
}

.tilt-card:hover .spotlight-border,
.lab-shell:hover .spotlight-border,
.manifesto-card:hover .spotlight-border {
  opacity: 1;
}

/* Hero 区 */
.hero-grid {
  display: grid;
  grid-template-columns: 1.12fr 0.88fr;
  align-items: center;
  gap: 2.5rem;
}

.eyebrow-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.4rem 0.95rem;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: rgba(255, 255, 255, 0.04);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.14em;
  color: var(--accent-1);
  margin-bottom: 1.2rem;
}

.hero-title {
  margin: 0 0 1.2rem;
}

.scramble-text {
  display: block;
  font-family: var(--font-display);
  font-size: clamp(2.8rem, 5.5vw, 4.6rem);
  font-weight: 900;
  line-height: 1.08;
  letter-spacing: 0.12em;
  filter: drop-shadow(0 0 28px var(--accent-glow));
}

.hero-title-sub {
  display: block;
  margin-top: 0.6rem;
  font-family: var(--font-display);
  font-size: clamp(1.2rem, 2.2vw, 1.75rem);
  font-weight: 500;
  line-height: 1.45;
  color: var(--text-primary);
}

.hero-desc {
  color: var(--text-secondary);
  font-size: 1rem;
  max-width: 560px;
  margin: 0 0 1.8rem;
}

.hero-cta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 1rem;
  margin-bottom: 2rem;
}

.prism-btn {
  position: relative;
  display: inline-flex;
  padding: 2px;
  border: none;
  border-radius: 999px;
  background: transparent;
  overflow: hidden;
  cursor: pointer;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45), 0 0 24px var(--accent-glow);
  transition: transform 0.25s ease;
}

.prism-btn:hover {
  transform: translateY(-2px) scale(1.03);
}

.prism-btn-bg {
  position: absolute;
  inset: -120%;
  background: conic-gradient(from 0deg, var(--accent-1), var(--accent-2), var(--accent-3), var(--accent-1));
  animation: spinPrism 4s linear infinite;
}

@keyframes spinPrism {
  to { transform: rotate(360deg); }
}

.prism-btn-inner {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.8rem 1.6rem;
  border-radius: 999px;
  background: rgba(8, 12, 24, 0.92);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 700;
}

.ghost-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.8rem 1.4rem;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: 0.82rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.ghost-btn:hover {
  border-color: var(--accent-1);
  background: rgba(56, 189, 248, 0.14);
  transform: translateY(-2px);
}

.telemetry-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
  padding: 0.95rem 1rem;
  border-radius: 16px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  backdrop-filter: blur(18px);
}

.metric-box {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.metric-label {
  font-family: var(--font-mono);
  font-size: 0.62rem;
  letter-spacing: 0.1em;
  color: var(--text-muted);
}

.metric-value {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--accent-1);
}

/* 3D 洛伦兹全息舱 */
.holo-deck {
  position: relative;
  border-radius: 24px;
  border: 1px solid var(--border-strong);
  background: var(--bg-surface);
  backdrop-filter: blur(22px);
  box-shadow: var(--shadow-deep);
  overflow: hidden;
  transition: transform 0.2s ease-out;
}

.holo-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.85rem 1.2rem;
  border-bottom: 1px solid var(--border-subtle);
  font-family: var(--font-mono);
  font-size: 0.72rem;
}

.holo-tag { color: var(--accent-1); font-weight: 700; }
.holo-status { display: inline-flex; align-items: center; gap: 0.45rem; color: var(--accent-3); }

.holo-canvas-wrap {
  position: relative;
  width: 100%;
  height: 390px;
  background: radial-gradient(circle at center, rgba(16, 24, 48, 0.8), rgba(4, 7, 15, 0.96));
}

.full-canvas {
  width: 100%;
  height: 100%;
  display: block;
}

.holo-overlay-hint {
  position: absolute;
  bottom: 0.8rem;
  left: 50%;
  transform: translateX(-50%);
  padding: 0.3rem 0.8rem;
  border-radius: 99px;
  background: rgba(5, 8, 16, 0.74);
  border: 1px solid var(--border-subtle);
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-secondary);
  white-space: nowrap;
  pointer-events: none;
}

.holo-footer {
  padding: 0.75rem 1.2rem;
  border-top: 1px solid var(--border-subtle);
  background: rgba(0, 0, 0, 0.25);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--text-secondary);
  text-align: center;
  overflow-x: auto;
}

/* 实验室通用外壳 */
.section-head {
  max-width: 760px;
  margin-bottom: 2rem;
}

.section-index {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  letter-spacing: 0.18em;
  color: var(--accent-1);
  margin-bottom: 0.5rem;
}

.section-title {
  font-family: var(--font-display);
  font-size: clamp(1.8rem, 3.6vw, 2.8rem);
  font-weight: 700;
  line-height: 1.2;
  margin: 0 0 0.8rem;
  border: none;
  padding: 0;
}

.section-lead {
  color: var(--text-secondary);
  font-size: 0.98rem;
  margin: 0;
}

.section-lead strong { color: var(--text-primary); }

.lab-shell {
  position: relative;
  border-radius: 24px;
  border: 1px solid var(--border-strong);
  background: var(--bg-surface);
  backdrop-filter: blur(22px);
  box-shadow: var(--shadow-deep);
  overflow: hidden;
}

.lab-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
  padding: 0.95rem 1.25rem;
  border-bottom: 1px solid var(--border-subtle);
  background: rgba(4, 7, 15, 0.55);
}

.btn-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.chip-btn,
.icon-btn {
  padding: 0.45rem 0.9rem;
  border-radius: 999px;
  border: 1px solid var(--border-subtle);
  background: rgba(255, 255, 255, 0.04);
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 0.75rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chip-btn:hover,
.icon-btn:hover {
  color: #fff;
  border-color: var(--accent-1);
  background: rgba(56, 189, 248, 0.14);
}

.chip-btn.active {
  color: #04070f;
  font-weight: 700;
  border-color: transparent;
  background: var(--gradient-brand);
}

.icon-btn.accent {
  color: #04070f;
  font-weight: 700;
  background: linear-gradient(120deg, var(--accent-1), var(--accent-3));
  border-color: transparent;
}

.icon-btn.danger:hover {
  border-color: #fb7185;
  background: rgba(251, 113, 133, 0.16);
  color: #fda4af;
}

.lab-viewport {
  position: relative;
  width: 100%;
  height: 520px;
  background: #03050b;
  overflow: hidden;
  cursor: crosshair;
}

.flow-viewport {
  height: 500px;
}

.canvas-hud {
  position: absolute;
  pointer-events: none;
  z-index: 4;
}

.canvas-hud.top-left {
  top: 1rem;
  left: 1rem;
  display: grid;
  grid-template-columns: repeat(2, auto);
  gap: 0.4rem 1.1rem;
  padding: 0.7rem 0.95rem;
  border-radius: 10px;
  border: 1px solid var(--border-subtle);
  background: rgba(5, 8, 16, 0.74);
  backdrop-filter: blur(10px);
}

.hud-row {
  display: flex;
  flex-direction: column;
}

.hud-row span {
  font-family: var(--font-mono);
  font-size: 0.6rem;
  color: var(--text-muted);
}

.hud-row strong {
  font-family: var(--font-mono);
  font-size: 0.84rem;
  color: var(--accent-1);
}

.canvas-hud.bottom-left {
  bottom: 1rem;
  left: 1rem;
}

.hint-pill {
  display: inline-block;
  padding: 0.4rem 0.85rem;
  border-radius: 999px;
  border: 1px solid var(--border-subtle);
  background: rgba(5, 8, 16, 0.78);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--text-secondary);
}

.lab-sliders {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.4rem;
  padding: 1.1rem 1.4rem;
  border-top: 1px solid var(--border-subtle);
  background: rgba(4, 7, 15, 0.58);
}

.slider-control {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--text-secondary);
}

.slider-control span {
  display: flex;
  justify-content: space-between;
}

.slider-control strong { color: var(--accent-1); }

input[type='range'] {
  width: 100%;
  accent-color: var(--accent-1);
  cursor: pointer;
}

/* 宣言卡片 */
.manifesto-card {
  position: relative;
  text-align: center;
  padding: 3.2rem 2rem;
  border-radius: 24px;
  border: 1px solid var(--border-strong);
  background: linear-gradient(135deg, rgba(16, 23, 44, 0.78), rgba(9, 13, 26, 0.86));
  backdrop-filter: blur(22px);
  box-shadow: var(--shadow-deep);
  overflow: hidden;
}

.manifesto-badge {
  font-family: var(--font-mono);
  font-size: 0.74rem;
  letter-spacing: 0.2em;
  color: var(--accent-3);
  margin-bottom: 1rem;
}

.manifesto-quote {
  font-family: var(--font-display);
  font-size: clamp(1.3rem, 2.8vw, 2rem);
  line-height: 1.5;
  max-width: 800px;
  margin: 0 auto 1rem;
  padding: 0;
  border: none;
  background: var(--gradient-brand);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.manifesto-sub {
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 0.78rem;
  margin: 0 auto 1.8rem;
}

.manifesto-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 1rem;
}

/* 响应式 */
@media (max-width: 1024px) {
  .hero-grid { grid-template-columns: 1fr; }
  .telemetry-strip { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 720px) {
  .lab-sliders { grid-template-columns: 1fr; }
  .lab-viewport { height: 390px; }
  .sub-hud { border-radius: 18px; }
}
</style>
