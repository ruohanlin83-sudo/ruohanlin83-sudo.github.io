<template>
  <div class="nav-search-box">
    <!-- 引擎切换按钮：点击在 Google 和 百度 之间切换 -->
    <button
      type="button"
      class="engine-toggle"
      @click="toggleEngine"
      :title="`当前引擎：${engine === 'google' ? 'Google' : '百度'}（点击切换）`"
    >
      {{ engine === 'google' ? 'G' : '度' }}
    </button>

    <!-- 搜索输入框：监听回车键 @keyup.enter -->
    <input
      v-model="keyword"
      type="text"
      class="search-input"
      :placeholder="engine === 'google' ? 'Google 检索...' : '百度一下...'"
      @keyup.enter="handleSearch"
    />

    <!-- 搜索触发图标按钮 -->
    <button type="button" class="search-btn" @click="handleSearch" aria-label="Search">
      🔍
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// 响应式状态：默认使用 Google，记录用户输入的关键词
const engine = ref('google')
const keyword = ref('')

// 切换搜索引擎
const toggleEngine = () => {
  engine.value = engine.value === 'google' ? 'baidu' : 'google'
}

// 执行检索跳转
const handleSearch = () => {
  const query = keyword.value.trim()
  if (!query) return // 空输入不触发跳转

  // 关键点：对中文和特殊符号（如 C++、#、&）进行安全 URL 编码
  const encoded = encodeURIComponent(query)

  // TODO: 请你根据 engine.value 的值，拼接出对应的 targetUrl
  // 提示：Google 为 `https://www.google.com/search?q=${encoded}`
  //       百度为   `https://www.baidu.com/s?wd=${encoded}`
  const targetUrl = engine.value === 'google'
    ? `https://www.google.com/search?q=${encoded}`
    : `https://www.baidu.com/s?wd=${encoded}`

  // 在新标签页打开搜索结果，避免覆盖当前博客页面
  window.open(targetUrl, '_blank', 'noopener,noreferrer')
}
</script>

<style scoped>
.nav-search-box {
  display: flex;
  align-items: center;
  background: rgba(15, 23, 42, 0.55);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 20px;
  padding: 2px 8px;
  margin: 0 12px;
  transition: border-color 0.25s ease, box-shadow 0.25s ease;
}

.nav-search-box:focus-within {
  border-color: var(--vp-c-brand-1);
  box-shadow: 0 0 10px rgba(244, 63, 94, 0.25);
}

.engine-toggle {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--vp-c-brand-2);
  background: rgba(244, 63, 94, 0.15);
  border-radius: 50%;
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  margin-right: 6px;
  transition: transform 0.2s ease;
}

.engine-toggle:hover {
  transform: scale(1.1);
}

.search-input {
  background: transparent;
  border: none;
  outline: none;
  color: #f8fafc;
  font-size: 0.85rem;
  width: 140px;
  transition: width 0.3s ease;
}

/* 鼠标点进去输入时，搜索框优雅加宽 */
.search-input:focus {
  width: 190px;
}

.search-input::placeholder {
  color: #94a3b8;
}

.search-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 0.8rem;
  padding: 0 4px;
  opacity: 0.8;
  transition: opacity 0.2s;
}

.search-btn:hover {
  opacity: 1;
}

/* 手机端窄屏下适当缩小宽度，防止挤压顶部导航栏 */
@media (max-width: 768px) {
  .search-input {
    width: 90px;
  }
  .search-input:focus {
    width: 110px;
  }
}
</style>