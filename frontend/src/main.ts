import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import en from 'element-plus/es/locale/lang/en'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './styles.css'
import { appLocale } from './locales'
import { activeUiDna, applyUiDna } from './config/uiDna'
import { appMeta } from './appMeta'

const elementLocale = appLocale === 'zh-CN' ? zhCn : en

applyUiDna(activeUiDna)
document.title = appMeta.pageTitle || appMeta.name
createApp(App).use(createPinia()).use(router).use(ElementPlus, { locale: elementLocale }).mount('#app')
