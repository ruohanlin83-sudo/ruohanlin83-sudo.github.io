# 🏛️ Narrarch's Sanctuary 站点架构与组件记忆档案馆

> **使用指南**：本文件由 `map_project.py` 自动扫描生成。上半部分记录每个 `.vue` 零件的功能与交互细节，下半部分以 `.md` 页面为主视角展示各页面装配了哪些零件。

---

## 📦 第一部分：Vue 组件功能详情卡 (`docs/.vitepress/theme/components/`)

### 🧩 `ExperimentHeader.vue`
- **挂载方式**：🌐 全局自动插槽 (`doc-before`)
- **核心作用**：普通文章与实验记录的自动档案信息头
- **视觉与交互**：渲染在文章正文最顶端，自动读取顶部 YAML 的 title/date/category/status 拼装成卡片
- **记忆与状态**：通过 VitePress 的 useData().frontmatter 动态响应式读取当前页面元数据
- **修改高频点**：新增支持的 YAML 元数据字段（如作者、耗时）需在本组件模板中补充渲染

### 🧩 `HeroBanner.vue`
- **挂载方式**：🏷️ `.md` 标签调用 (`<HeroBanner />`) ➔ 用于: `index.md`
- **核心作用**：首页底部的“观测站宣言”毛玻璃横幅卡片
- **视觉与交互**：跨栏玻璃拟态卡片，承接首页三栏特性卡片下方的视觉收尾
- **记忆与状态**：无状态（静态展示组件，通过 `<HeroBanner />` 手动嵌入 docs/index.md）
- **修改高频点**：修改宣言文案或内部排版直接编辑本文件 `<template>`

### 🧩 `IntroSplash.vue`
- **挂载方式**：🌐 全局自动插槽 (`layout-top`)
- **核心作用**：全屏启动视频遮罩与流光棱镜按钮
- **视觉与交互**：暗夜渐变遮罩 + 多层混合旋转流光按钮(ENTER)，点击后全屏播放 /intro.mp4，右上角带跳过按钮，播完平滑淡出
- **记忆与状态**：使用 sessionStorage('sanctuary_intro_played')，同一浏览器标签页会话内只触发一次
- **修改高频点**：换视频改 `<video src="/intro.mp4">`；改按钮文字需同步改 `<button>` 和 .text-overlay 两处

### 🧩 `NavMascot.vue`
- **挂载方式**：🌐 全局自动插槽 (`nav-bar-title-after`)
- **核心作用**：顶部导航栏左上角标题旁的动态 GIF 表情徽章
- **视觉与交互**：紧跟在网站标题右侧，鼠标悬停时 Q 弹放大并轻微旋转
- **记忆与状态**：无状态（纯视觉氛围装饰）
- **修改高频点**：更换动图只需替换 docs/public/mascot.gif 或修改 `<img>` 的 src 路径

### 🧩 `NavSearchBar.vue`
- **挂载方式**：🌐 全局自动插槽 (`nav-bar-content-before`)
- **核心作用**：（待补充）
- **视觉与交互**：（待补充）
- **记忆与状态**：（待补充）
- **修改高频点**：（待补充）

### 🧩 `SidebarToggle.vue`
- **挂载方式**：🌐 全局自动插槽 (`layout-bottom`)
- **核心作用**：桌面端左下角侧边栏折叠控制器
- **视觉与交互**：固定悬浮在屏幕左下角，点击一键收起/展开左侧目录树，实现居中宽屏沉浸阅读
- **记忆与状态**：切换 html/body 的折叠状态类名以联动 custom.css 布局
- **修改高频点**：调整按钮位置修改 bottom/left 像素值

---

## 🌲 第二部分：各页面引用树（以 `.md` 文件为主视角）

### 📝 `anime/friend.md`
- **页面骨架**：`doc (默认文章三栏)`
- **页面构成**：纯文本 Markdown（仅加载全站公共基座）

### 📝 `anime/index.md`
- **页面骨架**：`page`
- **引用 `custom.css` 类**：`.anime-hub-grid`, `.anime-right-stack`, `.hub-card`

### 📝 `index.md`
- **页面骨架**：`home`
- **手动嵌入组件**：
  - `<HeroBanner />` ➔ `HeroBanner.vue`（首页底部的“观测站宣言”毛玻璃横幅卡片）

### 📝 `study/index.md`
- **页面骨架**：`doc (默认文章三栏)`
- **页面构成**：纯文本 Markdown（仅加载全站公共基座）

### 📝 `thoughts/first-note.md`
- **页面骨架**：`doc (默认文章三栏)`
- **页面构成**：纯文本 Markdown（仅加载全站公共基座）

### 📝 `thoughts/index.md`
- **页面骨架**：`doc (默认文章三栏)`
- **页面构成**：纯文本 Markdown（仅加载全站公共基座）

### 📝 `thoughts/nbody.md`
- **页面骨架**：`experiment`
- **页面构成**：纯文本 Markdown（仅加载全站公共基座）
