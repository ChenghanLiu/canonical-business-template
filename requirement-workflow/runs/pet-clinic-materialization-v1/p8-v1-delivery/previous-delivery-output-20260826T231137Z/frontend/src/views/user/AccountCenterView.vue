<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { http } from '../../api/http'
import { useAuthStore } from '../../stores/auth'
import PageHeader from '../../components/ui/PageHeader.vue'
import MetricCard from '../../components/ui/MetricCard.vue'
import StatusBadge from '../../components/ui/StatusBadge.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import LoadingState from '../../components/ui/LoadingState.vue'
import ErrorState from '../../components/ui/ErrorState.vue'
import WorkflowTimeline from '../../components/ui/WorkflowTimeline.vue'
import FormSection from '../../components/ui/FormSection.vue'
import { apiMessage, money, pageContent, shortDate } from '../../utils/presentation'
import EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'
import { firstImage, listOwnedMedia, type MediaAsset } from '../../utils/media'
import { statusLabel, t } from '../../locales'
import { term } from '../../config/terminology'
const auth = useAuthStore()
const loading = ref(true)
const error = ref('')
const wallet = ref<any>(null)
const bookings = ref<any[]>([])
const orders = ref<any[]>([])
const rentals = ref<any[]>([])
const transactions = ref<any[]>([])
const feedback = ref<any[]>([])
const avatar = ref<MediaAsset[]>([])
const walletForm = reactive({ amount: 25, note: '' })
const passwordForm = reactive({ oldPassword: '', newPassword: '' })
function timeline(status: string) {
  const current = status || 'CREATED'
  return ['CREATED', 'PENDING', 'APPROVED', 'PROCESSING', 'COMPLETED'].map((label) => ({
    label,
    time: label === current ? t('common.recent') : '',
    detail: statusLabel(label),
    state: label === current ? 'current' : 'done'
  }))
}
async function load() {
  loading.value = true
  error.value = ''
  try {
    const [walletRes, txRes, bookingRes, orderRes, rentalRes, feedbackRes] = await Promise.all([
      http.get<any, any>('/api/wallet'),
      http.get<any, any>('/api/wallet/transactions'),
      http.get<any, any>('/api/bookings/mine'),
      http.get<any, any>('/api/orders/mine'),
      http.get<any, any>('/api/rentals/mine'),
      http.get<any, any>('/api/feedback/mine')
    ])
    wallet.value = walletRes.data
    transactions.value = pageContent(txRes.data)
    bookings.value = pageContent(bookingRes.data)
    orders.value = pageContent(orderRes.data)
    rentals.value = pageContent(rentalRes.data)
    feedback.value = pageContent(feedbackRes.data)
    if (auth.user?.id) avatar.value = await listOwnedMedia('USER', auth.user.id, 'AVATAR').catch(() => [])
  } catch (e) {
    error.value = apiMessage(e)
  } finally {
    loading.value = false
  }
}
function avatarImage() { return firstImage(avatar.value) }
async function mutateWallet(type: 'recharge' | 'debit' | 'refund') {
  if (walletForm.amount <= 0) return ElMessage.error(t('errors.badRequest'))
  try {
    await http.post(`/api/wallet/${type}`, walletForm)
    ElMessage.success(t('actions.update'))
    await load()
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
async function cancelBooking(id: number) {
  try { await http.post(`/api/bookings/${id}/cancel`); ElMessage.success(t('actions.cancel')); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function payOrder(id: number) {
  try { await http.post(`/api/orders/${id}/pay-demo`); ElMessage.success(statusLabel('PAID')); await load() }
  catch (e) { ElMessage.error(apiMessage(e)) }
}
async function changePassword() {
  if (!passwordForm.oldPassword || passwordForm.newPassword.length < 6) return ElMessage.error(t('auth.registrationRequired'))
  try {
    await http.put('/api/auth/password', passwordForm)
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    ElMessage.success(t('actions.update'))
  } catch (e) { ElMessage.error(apiMessage(e)) }
}
onMounted(load)
</script>
<template>
  
  <section>
    <PageHeader :title="t('account.title')" :description="t('account.description')" />
    <LoadingState v-if="loading" />
    <ErrorState v-else-if="error" :message="error" />
    <template v-else>
      <div class="metric-grid">
        <MetricCard :label="t('admin.wallet')" :value="money(wallet?.balance || 0)" />
        <MetricCard :label="term('reservation', 'plural')" :value="bookings.length" />
        <MetricCard :label="term('order', 'plural')" :value="orders.length" />
        <MetricCard :label="term('task', 'plural')" :value="rentals.length" />
      </div>
      <div class="detail-grid">
        <FormSection :title="t('account.profile')">
          <div class="profile-avatar">
            <img v-if="avatarImage()" :src="avatarImage()?.publicUrl" :alt="avatarImage()?.altText || auth.user?.displayName" />
            <span v-else>{{ auth.user?.displayName?.slice(0, 1) || auth.user?.username?.slice(0, 1) }}</span>
          </div>
          <p><strong>{{ t('auth.displayName') }}:</strong> {{ auth.user?.displayName }}</p>
          <p><strong>{{ t('auth.username') }}:</strong> {{ auth.user?.username }}</p>
          <p><strong>{{ t('auth.email') }}:</strong> {{ auth.user?.email }}</p>
          <p><strong>{{ t('admin.rolesColumn') }}:</strong> {{ auth.user?.roles.join(', ') }}</p>
          <EntityMediaEditor v-if="auth.user?.id" owner-type="USER" :owner-id="auth.user.id" slot-name="AVATAR" :title="t('account.avatar')" :description="t('media.boundToRecord')" @changed="avatar = $event" />
        </FormSection>
        <FormSection :title="t('admin.wallet')">
          <el-form label-position="top">
            <el-form-item :label="t('admin.amount')"><el-input-number v-model="walletForm.amount" :min="0.01" :precision="2" /></el-form-item>
            <el-form-item :label="t('admin.note')"><el-input v-model="walletForm.note" /></el-form-item>
            <el-button type="primary" @click="mutateWallet('recharge')">{{ t('actions.recharge') }}</el-button>
            <el-button @click="mutateWallet('debit')">{{ t('admin.debit') }}</el-button>
            <el-button @click="mutateWallet('refund')">{{ t('actions.refund') }}</el-button>
          </el-form>
        </FormSection>
        <FormSection :title="t('account.security')">
          <el-form label-position="top">
            <el-form-item :label="t('admin.currentPassword')"><el-input v-model="passwordForm.oldPassword" type="password" show-password /></el-form-item>
            <el-form-item :label="t('admin.newPassword')"><el-input v-model="passwordForm.newPassword" type="password" show-password /></el-form-item>
            <el-button type="primary" @click="changePassword">{{ t('account.changePassword') }}</el-button>
          </el-form>
        </FormSection>
      </div>
      <el-tabs class="ops-tabs">
        <el-tab-pane :label="term('reservation', 'plural')">
          <article v-for="b in bookings" :key="b.id" class="thin-card">
            <div class="row-between"><strong>{{ b.resource?.name }}</strong><StatusBadge :status="b.status" /></div>
            <p>{{ shortDate(b.startTime) }} - {{ shortDate(b.endTime) }} · {{ money(b.amount) }}</p>
            <WorkflowTimeline :items="timeline(b.status)" />
            <el-button v-if="!['COMPLETED','CANCELLED'].includes(b.status)" @click="cancelBooking(b.id)">{{ t('actions.cancel') }}</el-button>
          </article>
          <EmptyState v-if="!bookings.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
        </el-tab-pane>
        <el-tab-pane :label="term('order', 'plural')">
          <article v-for="o in orders" :key="o.id" class="thin-card">
            <div class="row-between"><strong>{{ o.orderNumber }}</strong><StatusBadge :status="o.paymentStatus" /></div>
            <p>{{ money(o.totalAmount) }} · {{ o.businessStatus }}</p>
            <p v-for="item in o.items" :key="item.id">{{ item.itemName }} × {{ item.quantity }}</p>
            <el-button v-if="o.paymentStatus === 'UNPAID'" @click="payOrder(o.id)">{{ statusLabel('PAID') }}</el-button>
          </article>
          <EmptyState v-if="!orders.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
        </el-tab-pane>
        <el-tab-pane :label="term('task', 'plural')">
          <article v-for="r in rentals" :key="r.id" class="thin-card">
            <div class="row-between"><strong>{{ r.resource?.name }}</strong><StatusBadge :status="r.status" /></div>
            <p>{{ shortDate(r.rentalStart) }} - {{ shortDate(r.expectedEnd) }} · {{ money(r.rentalPrice) }}</p>
          </article>
          <EmptyState v-if="!rentals.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
        </el-tab-pane>
        <el-tab-pane :label="t('dashboard.walletLedger')">
          <article v-for="tx in transactions" :key="tx.id" class="thin-card">
            <div class="row-between"><strong>{{ tx.type }}</strong><span>{{ money(tx.amount) }}</span></div>
            <p>{{ tx.note || t('common.notSet') }} · {{ shortDate(tx.createdAt) }}</p>
          </article>
          <EmptyState v-if="!transactions.length" :title="t('dashboard.noLedgerActivity')" :description="t('dashboard.noLedgerActivityDescription')" />
        </el-tab-pane>
        <el-tab-pane :label="term('feedback')">
          <article v-for="item in feedback" :key="item.id" class="thin-card">
            <div class="row-between"><strong>{{ item.subject }}</strong><StatusBadge :status="item.status" /></div>
            <p>{{ item.message }}</p>
            <p v-if="item.reply"><strong>{{ t('actions.reply') }}:</strong> {{ item.reply }}</p>
          </article>
          <EmptyState v-if="!feedback.length" :title="t('states.noData')" :description="t('states.emptyDescription')" />
        </el-tab-pane>
      </el-tabs>
    </template>
  </section>
</template>
