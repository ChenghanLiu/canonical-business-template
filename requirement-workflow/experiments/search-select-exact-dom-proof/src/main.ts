import { createApp, defineComponent, h, nextTick, onMounted, onUpdated, ref, resolveComponent, watch } from 'vue'
import type { VNodeRef } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './style.css'

type RootValue = HTMLElement | { $el?: unknown } | null

function rootElement(value: RootValue): HTMLElement | null {
  if (value instanceof HTMLElement) return value
  if (value && typeof value === 'object' && '$el' in value) {
    const candidate = value.$el
    return candidate instanceof HTMLElement ? candidate : null
  }
  return null
}

function ownedInput(root: HTMLElement | null, selector: string): HTMLInputElement | null {
  if (!root) return null
  const candidate = root.querySelector(selector)
  return candidate instanceof HTMLInputElement ? candidate : null
}

function applyOwnedInputLabel(root: HTMLElement | null, selector: string, label: string, owner: string): boolean {
  const input = ownedInput(root, selector)
  if (!input) return false
  input.setAttribute('aria-label', label)
  input.setAttribute('data-proof-owner', owner)
  return true
}

function elementRef(assign: (value: HTMLElement | null) => void): VNodeRef {
  return (value: unknown) => {
    assign(rootElement(value as RootValue))
  }
}

const SearchInputBaseline = defineComponent({
  name: 'SearchInputBaseline',
  props: {
    modelValue: { type: String, required: true },
    placeholder: { type: String, default: 'Search' },
  },
  emits: ['update:modelValue', 'search'],
  setup(props, { emit }) {
    const ElInput = resolveComponent('el-input')
    return () => h(ElInput, {
      modelValue: props.modelValue,
      placeholder: props.placeholder,
      clearable: true,
      'onUpdate:modelValue': (value: string) => emit('update:modelValue', String(value)),
      onKeyup: (event: KeyboardEvent) => {
        if (event.key === 'Enter') emit('search')
      },
    })
  },
})

const SearchInputDeclarative = defineComponent({
  name: 'SearchInputDeclarative',
  props: {
    modelValue: { type: String, required: true },
    placeholder: { type: String, default: 'Search' },
    ariaLabel: { type: String, default: 'Search resources' },
  },
  emits: ['update:modelValue', 'search'],
  setup(props, { emit }) {
    const ElInput = resolveComponent('el-input')
    return () => h(ElInput, {
      'aria-label': props.ariaLabel,
      modelValue: props.modelValue,
      placeholder: props.placeholder,
      clearable: true,
      'onUpdate:modelValue': (value: string) => emit('update:modelValue', String(value)),
      onKeyup: (event: KeyboardEvent) => {
        if (event.key === 'Enter') emit('search')
      },
    })
  },
})

const SearchInputExactDom = defineComponent({
  name: 'SearchInputExactDom',
  props: {
    owner: { type: String, required: true },
    modelValue: { type: String, required: true },
    placeholder: { type: String, default: 'Search' },
    accessibleName: { type: String, required: true },
  },
  emits: ['update:modelValue', 'search'],
  setup(props, { emit }) {
    const root = ref<HTMLElement | null>(null)
    const ElInput = resolveComponent('el-input')
    const apply = () => nextTick(() => {
      applyOwnedInputLabel(root.value, 'input.el-input__inner', props.accessibleName, props.owner)
    })
    onMounted(apply)
    onUpdated(apply)
    watch(() => props.accessibleName, apply)
    return () => h('div', {
      class: 'search-exact-dom-root',
      'data-proof-owner': props.owner,
      ref: elementRef((value) => { root.value = value }),
    }, [
      h(ElInput, {
        modelValue: props.modelValue,
        placeholder: props.placeholder,
        clearable: true,
        'onUpdate:modelValue': (value: string) => emit('update:modelValue', String(value)),
        onKeyup: (event: KeyboardEvent) => {
          if (event.key === 'Enter') emit('search')
        },
      }),
    ])
  },
})

const FilterBarBaseline = defineComponent({
  name: 'FilterBarBaseline',
  props: {
    search: { type: String, required: true },
    category: { type: String, default: '' },
  },
  emits: ['update:search', 'update:category', 'apply', 'reset'],
  setup(props, { emit }) {
    const ElSelect = resolveComponent('el-select')
    const ElOption = resolveComponent('el-option')
    return () => h('div', { class: 'filter-bar' }, [
      h(SearchInputBaseline, {
        modelValue: props.search,
        'onUpdate:modelValue': (value: string) => emit('update:search', value),
        onSearch: () => emit('apply'),
      }),
      h(ElSelect, {
        modelValue: props.category,
        placeholder: 'Category',
        clearable: true,
        'onUpdate:modelValue': (value: string) => emit('update:category', String(value || '')),
      }, () => [
        h(ElOption, { label: 'Catalog', value: 'Equipment' }),
        h(ElOption, { label: 'Venue', value: 'Venue' }),
        h(ElOption, { label: 'Reservation', value: 'Service' }),
      ]),
    ])
  },
})

const FilterBarSelectDeclarative = defineComponent({
  name: 'FilterBarSelectDeclarative',
  props: {
    category: { type: String, default: '' },
  },
  emits: ['update:category'],
  setup(props, { emit }) {
    const ElSelect = resolveComponent('el-select')
    const ElOption = resolveComponent('el-option')
    return () => h('div', { class: 'filter-bar' }, [
      h(ElSelect, {
        'aria-label': 'Filter resources',
        modelValue: props.category,
        placeholder: 'Category',
        clearable: true,
        'onUpdate:modelValue': (value: string) => emit('update:category', String(value || '')),
      }, () => [
        h(ElOption, { label: 'Catalog', value: 'Equipment' }),
        h(ElOption, { label: 'Venue', value: 'Venue' }),
        h(ElOption, { label: 'Reservation', value: 'Service' }),
      ]),
    ])
  },
})

const SelectExactDom = defineComponent({
  name: 'SelectExactDom',
  props: {
    owner: { type: String, required: true },
    modelValue: { type: String, default: '' },
    accessibleName: { type: String, required: true },
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const root = ref<HTMLElement | null>(null)
    const ElSelect = resolveComponent('el-select')
    const ElOption = resolveComponent('el-option')
    const apply = () => nextTick(() => {
      applyOwnedInputLabel(root.value, 'input.el-select__input[role="combobox"], input.el-select__input', props.accessibleName, props.owner)
    })
    onMounted(apply)
    onUpdated(apply)
    watch(() => [props.accessibleName, props.modelValue], apply)
    return () => h('div', {
      class: 'select-exact-dom-root',
      'data-proof-owner': props.owner,
      ref: elementRef((value) => { root.value = value }),
    }, [
      h(ElSelect, {
        modelValue: props.modelValue,
        placeholder: 'Category',
        clearable: true,
        'onUpdate:modelValue': (value: string) => emit('update:modelValue', String(value || '')),
        onVisibleChange: () => apply(),
      }, () => [
        h(ElOption, { label: 'Catalog', value: 'Equipment' }),
        h(ElOption, { label: 'Venue', value: 'Venue' }),
        h(ElOption, { label: 'Reservation', value: 'Service' }),
      ]),
    ])
  },
})

const App = defineComponent({
  name: 'SearchSelectExactDomProofApp',
  setup() {
    const search = ref('')
    const category = ref('')
    const toggle = ref(true)
    const searchA = ref('Search resources A')
    const searchB = ref('Search resources B')
    const selectA = ref('Filter resources A')
    const selectB = ref('Filter resources B')
    const selectedA = ref('')
    const selectedB = ref('')
    const ElButton = resolveComponent('el-button')
    return () => h('main', [
      h('h1', 'Search Select Exact DOM Proof'),
      h('p', { class: 'note' }, 'Customer-shaped proof fixture for exact native targets.'),
      h('div', { class: 'fixture-grid' }, [
        h('section', { class: 'case', 'data-case-id': 'search-baseline' }, [
          h('h2', 'Search baseline'),
          h(FilterBarBaseline, {
            search: search.value,
            category: category.value,
            'onUpdate:search': (value: string) => { search.value = value },
            'onUpdate:category': (value: string) => { category.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'search-declarative' }, [
          h('h2', 'Search declarative'),
          h(SearchInputDeclarative, {
            modelValue: search.value,
            ariaLabel: 'Search resources declarative',
            'onUpdate:modelValue': (value: string) => { search.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'search-exact-a' }, [
          h('h2', 'Search exact A'),
          toggle.value ? h(SearchInputExactDom, {
            owner: 'search-a',
            modelValue: search.value,
            accessibleName: searchA.value,
            'onUpdate:modelValue': (value: string) => { search.value = value },
          }) : null,
        ]),
        h('section', { class: 'case', 'data-case-id': 'search-exact-b' }, [
          h('h2', 'Search exact B'),
          h(SearchInputExactDom, {
            owner: 'search-b',
            modelValue: search.value,
            accessibleName: searchB.value,
            'onUpdate:modelValue': (value: string) => { search.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'select-baseline' }, [
          h('h2', 'Select baseline'),
          h(FilterBarBaseline, {
            search: search.value,
            category: category.value,
            'onUpdate:search': (value: string) => { search.value = value },
            'onUpdate:category': (value: string) => { category.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'select-declarative' }, [
          h('h2', 'Select declarative'),
          h(FilterBarSelectDeclarative, {
            category: category.value,
            'onUpdate:category': (value: string) => { category.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'select-exact-a' }, [
          h('h2', 'Select exact A'),
          toggle.value ? h(SelectExactDom, {
            owner: 'select-a',
            modelValue: selectedA.value,
            accessibleName: selectA.value,
            'onUpdate:modelValue': (value: string) => { selectedA.value = value },
          }) : null,
        ]),
        h('section', { class: 'case', 'data-case-id': 'select-exact-b' }, [
          h('h2', 'Select exact B'),
          h(SelectExactDom, {
            owner: 'select-b',
            modelValue: selectedB.value,
            accessibleName: selectB.value,
            'onUpdate:modelValue': (value: string) => { selectedB.value = value },
          }),
        ]),
        h('section', { class: 'case', 'data-case-id': 'lifecycle-controls' }, [
          h('h2', 'Lifecycle controls'),
          h('div', { class: 'multi-row' }, [
            h(ElButton, { id: 'toggle-exact-controls', onClick: () => { toggle.value = !toggle.value } }, () => 'Toggle exact A'),
            h(ElButton, { id: 'update-labels', onClick: () => {
              searchA.value = 'Search resources A updated'
              searchB.value = 'Search resources B updated'
              selectA.value = 'Filter resources A updated'
              selectB.value = 'Filter resources B updated'
            } }, () => 'Update labels'),
            h(ElButton, { id: 'change-select-a', onClick: () => { selectedA.value = selectedA.value ? '' : 'Venue' } }, () => 'Change select A'),
          ]),
        ]),
      ]),
    ])
  },
})

createApp(App).use(ElementPlus).mount('#app')
