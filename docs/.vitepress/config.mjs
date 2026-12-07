import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig({

  title: "Narrarch",
  description: "record and experience",
  themeConfig: {
    // https://vitepress.dev/reference/default-theme-config
    nav: [
      { text: '首页', link: '/' },
      { text: '动漫观测站', link: '/anime/' },
      { text: '学习与代码', link: '/study/' },
      { text: '混沌观测站', link: '/aetherium/' },
      { text: '思辨随笔', link: '/thoughts/' }
    ],

    sidebar: {
      '/anime/': [
        {
          text: '动漫观测站',
          items: [
            { text: '频道总览', link: '/anime/' },
            { text: '友人帐随笔', link: '/anime/friend' }
          ]
        }
      ],
      '/thoughts/': [
        {
          text: '思辨与实验档案',
          items: [
            { text: '频道导读', link: '/thoughts/' },
            { text: '第一篇工程笔记', link: '/thoughts/first-note' },
            { text: '三体天体数值模拟', link: '/thoughts/nbody' }
          ]
        }
      ],
      '/study/': [
        {
          text: '学习与代码',
          items: [
            { text: '学习索引', link: '/study/' }
          ]
        }
      ]
    },

  socialLinks: [
      { icon: 'github', link: 'https://github.com/ruohanlin83-sudo' }
    ]
  }
})
