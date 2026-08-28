import { createApp, defineComponent, h, nextTick, onMounted, ref, resolveComponent } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './style.css'

const SearchInputLike = defineComponent({
  name: 'SearchInputLike',
  props: {
    modelValue: { type: String, default: '' },
    placeholder: { type: String, default: 'Search placeholder' },
    ariaLabel: { type: String, default: '' },
    titleText: { type: String, default: '' }
  },
  inheritAttrs: false,
  setup(props, { attrs }) {
    const ElInput = resolveComponent('el-input')
    return () => h('div', { class: 'case-body' }, [
      h('p', { class: 'note' }, 'SearchInput-like wrapper with explicit attr control'),
      h(ElInput, {
        modelValue: props.modelValue,
        placeholder: props.placeholder,
        clearable: true,
        ...(props.ariaLabel ? { ariaLabel: props.ariaLabel } : {}),
        ...(props.titleText ? { title: props.titleText } : {}),
        ...attrs
      })
    ])
  }
})

const SearchInputNoForward = defineComponent({
  name: 'SearchInputNoForward',
  props: {
    modelValue: { type: String, default: '' },
    placeholder: { type: String, default: 'Search placeholder' }
  },
  inheritAttrs: false,
  setup(props) {
    const ElInput = resolveComponent('el-input')
    return () => h(ElInput, {
      modelValue: props.modelValue,
      placeholder: props.placeholder,
      clearable: true
    })
  }
})

const ScopedUpload = defineComponent({
  name: 'ScopedUpload',
  props: {
    uid: { type: String, required: true },
    label: { type: String, required: true },
    outerAria: { type: String, default: '' },
    imperative: { type: Boolean, default: false }
  },
  setup(props) {
    const root = ref(null)
    const ElUpload = resolveComponent('el-upload')
    const apply = () => {
      if (!props.imperative || !root.value) return
      const fileInput = root.value.querySelector('input[type="file"].el-upload__input')
      if (!fileInput) return
      fileInput.setAttribute('aria-label', props.label)
      fileInput.setAttribute('data-proof-owner', props.uid)
    }
    onMounted(() => nextTick(apply))
    return () => h('section', { class: 'upload-scope', 'data-upload-scope': props.uid, ref: root }, [
      h(ElUpload, {
        drag: true,
        autoUpload: false,
        action: '#',
        ...(props.outerAria ? { ariaLabel: props.outerAria } : {})
      }, {
        default: () => h('div', { class: 'upload-copy' }, `Upload area ${props.uid}`)
      })
    ])
  }
})

const App = defineComponent({
  name: 'ElementPlusAccessibleNameProofApp',
  components: { SearchInputLike, SearchInputNoForward, ScopedUpload },
  setup() {
    const selectValue = ref('')
    const ElInput = resolveComponent('el-input')
    const ElSelect = resolveComponent('el-select')
    const ElOption = resolveComponent('el-option')
    const option = () => h(ElOption, { label: 'One', value: 'one' })
    const section = (id, title, children) => h('section', { class: 'case', 'data-case-id': id }, [h('h2', title), ...children])
    const selectProps = extra => ({
      modelValue: selectValue.value,
      'onUpdate:modelValue': value => { selectValue.value = value },
      placeholder: 'Category',
      ...extra
    })
    return () => h('main', [
      h('h1', 'Element Plus Accessible Name Proof'),
      section('input-baseline', 'Input baseline', [
        h(ElInput, { placeholder: 'Search placeholder', clearable: true })
      ]),
      section('input-aria-label', 'Input aria-label attr', [
        h(ElInput, { 'aria-label': 'Search resources', placeholder: 'Search placeholder', clearable: true })
      ]),
      section('input-ariaLabel-prop', 'Input ariaLabel prop', [
        h(ElInput, { ariaLabel: 'Search via prop', placeholder: 'Search placeholder', clearable: true })
      ]),
      section('input-title', 'Input title attr', [
        h(ElInput, { title: 'Search title', placeholder: 'Search placeholder', clearable: true })
      ]),
      section('input-associated-label', 'Input native label ancestor', [
        h('label', { class: 'native-label' }, ['Search label ', h(ElInput, { placeholder: 'Search placeholder', clearable: true })])
      ]),
      section('input-wrapper-no-forward', 'Input wrapper no forwarding', [
        h(SearchInputNoForward, { 'aria-label': 'Dropped wrapper label' })
      ]),
      section('input-wrapper-explicit-prop', 'Input wrapper explicit prop', [
        h(SearchInputLike, { ariaLabel: 'Forwarded wrapper label' })
      ]),
      section('select-baseline', 'Select baseline', [
        h(ElSelect, selectProps({}), () => [option()])
      ]),
      section('select-aria-label', 'Select aria-label attr', [
        h(ElSelect, selectProps({ 'aria-label': 'Filter resources' }), () => [option()])
      ]),
      section('select-ariaLabel-prop', 'Select ariaLabel prop', [
        h(ElSelect, selectProps({ ariaLabel: 'Filter via prop' }), () => [option()])
      ]),
      section('select-title', 'Select title attr', [
        h(ElSelect, selectProps({ title: 'Filter title' }), () => [option()])
      ]),
      section('select-associated-label', 'Select native label ancestor', [
        h('label', { class: 'native-label' }, ['Filter label ', h(ElSelect, selectProps({}), () => [option()])])
      ]),
      section('upload-baseline', 'Upload baseline', [
        h(resolveComponent('el-upload'), { drag: true, autoUpload: false, action: '#' }, { default: () => h('div', 'Upload baseline') })
      ]),
      section('upload-outer-aria-label', 'Upload outer aria-label', [
        h(resolveComponent('el-upload'), { drag: true, autoUpload: false, action: '#', 'aria-label': 'Upload profile image' }, { default: () => h('div', 'Upload outer aria') })
      ]),
      section('upload-native-label-ancestor', 'Upload native label ancestor', [
        h('label', { class: 'native-label' }, ['Upload profile image ', h(resolveComponent('el-upload'), { drag: true, autoUpload: false, action: '#' }, { default: () => h('div', 'Upload inside label') })])
      ]),
      section('upload-scoped-imperative-a', 'Upload scoped imperative A', [
        h(ScopedUpload, { uid: 'A', label: 'Upload scoped A', imperative: true })
      ]),
      section('upload-scoped-imperative-b', 'Upload scoped imperative B', [
        h(ScopedUpload, { uid: 'B', label: 'Upload scoped B', imperative: true })
      ])
    ])
  }
})

createApp(App).use(ElementPlus).mount('#app')
