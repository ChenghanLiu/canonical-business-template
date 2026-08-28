<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import PageHeader from '../../components/ui/PageHeader.vue'
import FilterBar from '../../components/ui/FilterBar.vue'
import DataTable from '../../components/ui/DataTable.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import PaginationBar from '../../components/ui/PaginationBar.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { apiMessage, pageContent, pageTotal } from '../../utils/presentation'
import { statusLabel, t } from '../../locales'
import { term } from '../../config/terminology'

const props = defineProps<{ module: string }>()
const rows = ref<any[]>([])
const dialog = ref(false)
const form = reactive<Record<string, any>>({})
const search = ref('')
const page = ref(1)
const total = ref(0)
const loading = ref(false)
const error = ref('')
const actionNote = ref('')
const coverEditor = ref<any>(null)
const galleryEditor = ref<any>(null)

const config = computed(() => ({
  users: { title: t('admin.users'), url: '/api/admin/users', fields: ['id', 'username', 'email', 'displayName', 'enabled', 'roles'], create: ['username', 'email', 'displayName', 'password'] },
  categories: { title: term('category', 'plural'), url: '/api/categories', fields: ['id', 'name', 'status', 'sortOrder', 'description'], create: ['name', 'description', 'status', 'sortOrder'] },
  resources: { title: term('catalog', 'plural'), url: '/api/resources', fields: ['id', 'name', 'category', 'summary', 'status', 'displayPrice', 'capacity', 'stock', 'availableQuantity', 'totalQuantity'], create: ['name', 'category', 'summary', 'description', 'status', 'displayPrice', 'capacity', 'stock', 'totalQuantity', 'availableQuantity'] },
  bookings: { title: term('reservation', 'plural'), url: '/api/bookings', fields: ['id', 'user.username', 'resource.name', 'status', 'startTime', 'endTime'] },
  tasks: { title: term('task', 'plural'), url: '/api/tasks', fields: ['id', 'type', 'title', 'assignee.username', 'priority', 'status', 'scheduledAt', 'dueAt'], create: ['type', 'title', 'description', 'assigneeId', 'priority', 'scheduledAt', 'dueAt', 'note'] },
  orders: { title: term('order', 'plural'), url: '/api/orders', fields: ['id', 'orderNumber', 'user.username', 'paymentStatus', 'businessStatus', 'totalAmount'] },
  reviews: { title: term('review', 'plural'), url: '/api/reviews/moderation', fields: ['id', 'owner.username', 'targetType', 'targetId', 'rating', 'status', 'text'] },
  feedback: { title: term('feedback'), url: '/api/feedback', fields: ['id', 'user.username', 'subject', 'status', 'reply'] },
  content: { title: t('admin.content'), url: '/api/content/announcements', fields: ['id', 'title', 'published', 'createdAt'], create: ['title', 'content', 'published'] },
  banners: { title: t('admin.banners'), url: '/api/content/banners', fields: ['id', 'title', 'linkUrl', 'sortOrder', 'enabled'], create: ['title', 'linkUrl', 'sortOrder', 'enabled'] },
  notifications: { title: term('notification', 'plural'), url: '/api/notifications', fields: ['id', 'type', 'title', 'user.username', 'read', 'relatedEntityType', 'createdAt'] }
}[props.module] || { title: props.module, url: '', fields: [] }))
const columnLabels: Record<string, string> = {
  id: t('admin.id'), username: t('admin.username'), email: t('admin.email'), displayName: t('admin.displayName'), enabled: t('admin.enabled'), roles: t('admin.rolesColumn'),
  name: t('admin.name'), category: t('admin.category'), summary: t('admin.summary'), description: t('admin.description'), status: t('admin.status'), sortOrder: t('admin.sortOrder'),
  displayPrice: t('admin.displayPrice'), capacity: t('admin.capacity'), stock: t('admin.stock'), availableQuantity: t('admin.availableQuantity'), totalQuantity: t('admin.totalQuantity'), password: t('admin.password'),
  'user.username': t('admin.user'), 'resource.name': t('admin.resource'), startTime: t('admin.startTime'), endTime: t('admin.endTime'),
  title: t('admin.title'), type: t('admin.type'), 'assignee.username': t('admin.assignee'), assigneeId: t('admin.assigneeId'), priority: t('admin.priority'), scheduledAt: t('admin.scheduledAt'), dueAt: t('admin.dueAt'), note: t('admin.note'),
  orderNumber: t('admin.orderNumber'), paymentStatus: t('admin.paymentStatus'), businessStatus: t('admin.businessStatus'), totalAmount: t('admin.totalAmount'),
  published: t('admin.published'), read: t('admin.read'), reply: t('admin.reply'), content: t('admin.contentBody'), linkUrl: t('admin.linkUrl'),
  'owner.username': t('admin.owner'), targetType: t('admin.targetType'), targetId: t('admin.targetId'), rating: t('admin.rating'), text: t('admin.text'),
  createdAt: t('admin.createdAt'), relatedEntityType: t('admin.relatedEntityType')
}
const columns = computed(() => config.value.fields.map((field: string) => ({ label: columnLabels[field] || field, prop: field })))

function value(row: any, path: string) { return path.split('.').reduce((obj, key) => obj?.[key], row) }
async function load() {
  loading.value = true
  error.value = ''
  try {
    const res = await http.get<any, any>(config.value.url, { params: { ...(search.value ? { q: search.value } : {}), page: page.value - 1, size: 10 } })
    rows.value = pageContent(res.data)
    total.value = pageTotal(res.data)
  } catch (e) {
    error.value = apiMessage(e)
  } finally {
    loading.value = false
  }
}
function openCreate(row?: any) {
  Object.keys(form).forEach((k) => delete form[k])
  Object.assign(form, row || {})
  if (!row && props.module === 'resources') Object.assign(form, { status: 'ACTIVE', totalQuantity: 1, availableQuantity: 1 })
  if (!row && props.module === 'categories') Object.assign(form, { status: 'ACTIVE', sortOrder: 0 })
  if (!row && props.module === 'tasks') Object.assign(form, { type: 'GENERAL', priority: 'NORMAL' })
  if (!row && props.module === 'content') Object.assign(form, { published: true })
  if (!row && props.module === 'banners') Object.assign(form, { enabled: true, sortOrder: 0 })
  dialog.value = true
}
async function save() {
  try {
    const payload = { ...form }
    if (props.module === 'resources' && !payload.status) payload.status = 'ACTIVE'
    if (props.module === 'categories' && !payload.status) payload.status = 'ACTIVE'
    if (props.module === 'content' && payload.published == null) payload.published = true
    if (props.module === 'banners') {
      if (payload.enabled == null) payload.enabled = true
      if (payload.sortOrder == null) payload.sortOrder = 0
    }
    let res: any
    if (form.id && ['resources','users','categories'].includes(props.module)) res = await http.put<any, any>(`${config.value.url}/${form.id}`, payload)
    else if (form.id && props.module === 'content') res = await http.put<any, any>(`${config.value.url}/${form.id}`, payload)
    else if (form.id && props.module === 'banners') res = await http.put<any, any>(`${config.value.url}/${form.id}`, payload)
    else res = await http.post<any, any>(config.value.url, payload)
    if (res?.data) Object.assign(form, res.data)
    if (coverEditor.value?.uploadPending && form.id) await coverEditor.value.uploadPending(form.id)
    if (galleryEditor.value?.uploadPending && form.id) await galleryEditor.value.uploadPending(form.id)
    ElMessage.success(t('actions.save'))
    if (!['resources', 'content', 'banners'].includes(props.module)) dialog.value = false
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function remove(row: any) {
  try {
    await http.delete(`${config.value.url}/${row.id}`)
    ElMessage.success(t('actions.delete'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function approve(row: any, approveValue: boolean) {
  try {
    await http.post(`/api/bookings/${row.id}/${approveValue ? 'approve' : 'reject'}`, { note: actionNote.value || (approveValue ? t('actions.approve') : t('actions.reject')) })
    actionNote.value = ''
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function reservationAction(row: any, action: string) {
  try { await http.post(`/api/bookings/${row.id}/${action}`, { note: actionNote.value || action }); actionNote.value = ''; await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function rentalStatus(row: any, status: string) {
  try { await http.post(`/api/rentals/${row.id}/status/${status}`); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function pay(row: any) {
  try { await http.post(`/api/orders/${row.id}/pay-demo`); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function orderAction(row: any, action: string) {
  try { await http.post(`/api/orders/${row.id}/${action}`); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function taskAction(row: any, action: string) {
  try { await http.post(`/api/tasks/${row.id}/${action}`, action === 'issue' ? { note: 'Issue reviewed by admin' } : {}); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function moderateReview(row: any, status: string) {
  try { await http.post(`/api/reviews/${row.id}/moderate`, { status }); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function reply(row: any) {
  try {
    await http.post(`/api/feedback/${row.id}/reply`, { status: form.status || 'RESOLVED', reply: form.reply || t('actions.reply') })
    dialog.value = false
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
function rowRoles(row: any) { return Array.isArray(row.roles) ? row.roles.join(', ') : row.roles }
function mediaOwner() {
  if (props.module === 'resources') return 'RESOURCE'
  if (props.module === 'content') return 'ANNOUNCEMENT'
  if (props.module === 'banners') return 'BANNER'
  if (props.module === 'feedback') return 'FEEDBACK'
  if (props.module === 'reviews') return 'REVIEW'
  if (props.module === 'tasks') return 'TASK'
  return ''
}
onMounted(load)
watch(() => props.module, () => { page.value = 1; load() })
</script>
<template>
  <section>
    <PageHeader :title="config.title" :description="t('admin.crudDescription')" :action-label="config.create ? t('actions.create') : undefined" @action="openCreate" />
    <FilterBar :search="search" @update:search="search = $event" @apply="load" @reset="search = ''; load()" />
    <ErrorState v-if="error" :message="error" />
    <el-table v-else class="data-table-v2" :data="rows" :loading="loading" border>
      <el-table-column v-for="col in columns" :key="col.prop" :label="col.label">
        <template #default="{ row }">
          <StatusBadge v-if="/status/i.test(col.prop) || col.prop === 'enabled' || col.prop === 'published'" :status="String(value(row, col.prop))" />
          <span v-else-if="col.prop === 'roles'">{{ rowRoles(row) }}</span>
          <span v-else>{{ value(row, col.prop) }}</span>
        </template>
      </el-table-column>
      <el-table-column :label="t('admin.actions')" width="260">
        <template #default="{ row }">
          <el-button v-if="config.create" size="small" @click="openCreate(row)">{{ t('actions.edit') }}</el-button>
          <el-button v-if="['resources','categories','content','banners'].includes(module)" size="small" type="danger" @click="remove(row)">{{ t('actions.delete') }}</el-button>
          <el-button v-if="module === 'bookings' && row.status === 'PENDING'" size="small" type="primary" @click="approve(row, true)">{{ t('actions.approve') }}</el-button>
          <el-button v-if="module === 'bookings' && row.status === 'PENDING'" size="small" type="danger" @click="approve(row, false)">{{ t('actions.reject') }}</el-button>
          <el-button v-if="module === 'bookings' && row.status === 'APPROVED'" size="small" @click="reservationAction(row, 'activate')">{{ t('actions.start') }}</el-button>
          <el-button v-if="module === 'bookings' && row.status === 'ACTIVE'" size="small" type="primary" @click="reservationAction(row, 'complete')">{{ t('actions.complete') }}</el-button>
          <el-button v-if="module === 'bookings' && !['COMPLETED','CANCELLED','REJECTED'].includes(row.status)" size="small" @click="reservationAction(row, 'cancel')">{{ t('actions.cancel') }}</el-button>
          <el-button v-if="module === 'orders' && row.paymentStatus === 'UNPAID'" size="small" @click="pay(row)">{{ statusLabel('PAID') }}</el-button>
          <el-button v-if="module === 'orders' && row.businessStatus === 'PAID'" size="small" @click="orderAction(row, 'fulfill')">{{ statusLabel('FULFILLED') }}</el-button>
          <el-button v-if="module === 'orders' && row.businessStatus === 'FULFILLED'" size="small" type="primary" @click="orderAction(row, 'complete')">{{ t('actions.complete') }}</el-button>
          <el-button v-if="module === 'orders' && row.paymentStatus === 'PAID'" size="small" @click="orderAction(row, 'refund-demo')">{{ t('actions.refund') }}</el-button>
          <el-button v-if="module === 'tasks' && row.status === 'PENDING'" size="small" @click="taskAction(row, 'start')">{{ t('actions.start') }}</el-button>
          <el-button v-if="module === 'tasks' && !['COMPLETED','CANCELLED'].includes(row.status)" size="small" @click="taskAction(row, 'issue')">{{ statusLabel('ISSUE_REPORTED') }}</el-button>
          <el-button v-if="module === 'tasks' && ['IN_PROGRESS','ISSUE_REPORTED'].includes(row.status)" size="small" type="primary" @click="taskAction(row, 'complete')">{{ t('actions.complete') }}</el-button>
          <el-button v-if="module === 'tasks' && !['COMPLETED','CANCELLED'].includes(row.status)" size="small" @click="taskAction(row, 'cancel')">{{ t('actions.cancel') }}</el-button>
          <el-button v-if="module === 'reviews' && row.status !== 'VISIBLE'" size="small" type="primary" @click="moderateReview(row, 'VISIBLE')">{{ statusLabel('VISIBLE') }}</el-button>
          <el-button v-if="module === 'reviews' && row.status !== 'HIDDEN'" size="small" @click="moderateReview(row, 'HIDDEN')">{{ statusLabel('HIDDEN') }}</el-button>
          <el-button v-if="module === 'feedback'" size="small" @click="openCreate(row)">{{ t('actions.reply') }}</el-button>
        </template>
      </el-table-column>
    </el-table>
    <EmptyState v-if="!loading && !error && !rows.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
    <PaginationBar v-if="total > 10" :page="page" :total="total" :size="10" @change="page = $event; load()" />
    <el-dialog v-model="dialog" :title="form.id ? t('actions.edit') : t('actions.create')">
      <el-form label-position="top">
        <el-form-item v-for="field in config.create" :key="field" :label="columnLabels[field] || field">
          <el-switch v-if="field === 'published' || field === 'enabled'" v-model="form[field]" />
          <el-select v-else-if="field === 'status'" v-model="form[field]"><el-option v-for="status in module === 'categories' ? ['ACTIVE','INACTIVE'] : ['ACTIVE','INACTIVE','MAINTENANCE']" :key="status" :label="statusLabel(status)" :value="status" /></el-select>
          <el-select v-else-if="field === 'priority'" v-model="form[field]"><el-option v-for="priority in ['LOW','NORMAL','HIGH','URGENT']" :key="priority" :label="statusLabel(priority)" :value="priority" /></el-select>
          <el-input-number v-else-if="field.toLowerCase().includes('quantity') || field === 'sortOrder' || field === 'capacity' || field === 'stock' || field === 'assigneeId'" v-model="form[field]" />
          <el-input-number v-else-if="field === 'displayPrice'" v-model="form[field]" :precision="2" />
          <el-input v-else v-model="form[field]" :type="field === 'password' ? 'password' : field === 'content' || field === 'description' ? 'textarea' : 'text'" />
        </el-form-item>
        <template v-if="module === 'feedback'">
          <el-form-item :label="t('admin.status')"><el-select v-model="form.status"><el-option :label="statusLabel('PROCESSING')" value="PROCESSING" /><el-option :label="statusLabel('RESOLVED')" value="RESOLVED" /></el-select></el-form-item>
          <el-form-item :label="t('admin.reply')"><el-input v-model="form.reply" type="textarea" rows="4" /></el-form-item>
        </template>
      </el-form>
      <template v-if="form.id && module === 'resources'">
        <EntityMediaEditor ref="coverEditor" owner-type="RESOURCE" :owner-id="form.id" slot-name="COVER" :title="t('media.coverImage')" :description="t('media.boundToRecord')" />
        <EntityMediaEditor ref="galleryEditor" owner-type="RESOURCE" :owner-id="form.id" slot-name="GALLERY" :title="t('media.gallery')" :description="t('media.boundToRecord')" multiple />
      </template>
      <template v-else-if="form.id && module === 'banners'">
        <EntityMediaEditor ref="coverEditor" owner-type="BANNER" :owner-id="form.id" slot-name="IMAGE" :title="t('media.coverImage')" :description="t('media.boundToRecord')" />
      </template>
      <template v-else-if="form.id && module === 'content'">
        <EntityMediaEditor ref="coverEditor" owner-type="ANNOUNCEMENT" :owner-id="form.id" slot-name="COVER" :title="t('media.coverImage')" :description="t('media.boundToRecord')" />
      </template>
      <template v-else-if="form.id && ['feedback','reviews','tasks'].includes(module)">
        <EntityMediaEditor :owner-type="mediaOwner()" :owner-id="form.id" slot-name="ATTACHMENT" :title="t('media.gallery')" readonly multiple />
      </template>
      <p v-if="!form.id && ['resources', 'content', 'banners'].includes(module)" class="card-meta">{{ t('media.saveFirst') }}</p>
      <template #footer><el-button @click="dialog=false">{{ t('actions.cancel') }}</el-button><el-button type="primary" @click="module === 'feedback' ? reply(form) : save()">{{ module === 'feedback' ? t('actions.reply') : t('actions.save') }}</el-button></template>
    </el-dialog>
  </section>
</template>
