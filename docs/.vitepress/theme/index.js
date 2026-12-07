import { h } from 'vue'
import DefaultTheme from 'vitepress/theme'
import './custom.css'

import SidebarToggle from './components/SidebarToggle.vue'
import NavSearchBar from './components/NavSearchBar.vue'
import ExperimentHeader from './components/ExperimentHeader.vue'
import HeroBanner from './components/HeroBanner.vue'
import NavMascot from './components/NavMascot.vue'
import IntroSplash from './components/IntroSplash.vue'
import AmbientParticles from './components/AmbientParticles.vue'


export default {
  extends: DefaultTheme,

  Layout() {
    return h(DefaultTheme.Layout, null, {
      'layout-bottom': () => [h(SidebarToggle), h(AmbientParticles)],
      'nav-bar-content-before': () => h(NavSearchBar),
      'doc-before': () => h(ExperimentHeader),
      'nav-bar-title-after': () => h(NavMascot),
      'layout-top': () => h(IntroSplash),
    })
  },

  // 注册可在 Markdown 正文中直接调用的自定义标签组件
  enhanceApp({ app }) {
    app.component('HeroBanner', HeroBanner)
  }
}
