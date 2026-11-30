import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import en from 'element-plus/es/locale/lang/en'
import zh from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
import './styles.css'
import App from './App.vue'
import router from './router'
import { appLocale } from './locales'
import { appMeta } from './appMeta'

document.title = appMeta.name
document.documentElement.lang = appLocale
createApp(App).use(createPinia()).use(router).use(ElementPlus, { locale: appLocale === 'zh-CN' ? zh : en }).mount('#app')
