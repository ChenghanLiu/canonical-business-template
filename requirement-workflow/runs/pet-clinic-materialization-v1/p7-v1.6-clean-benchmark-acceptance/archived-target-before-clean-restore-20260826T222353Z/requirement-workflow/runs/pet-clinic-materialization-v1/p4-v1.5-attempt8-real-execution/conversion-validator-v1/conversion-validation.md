# Conversion Validation Report

Validator version: `1`
Project: `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
Overall status: **MANUAL_REVIEW_REQUIRED**

## Summary

| Area | Status | Summary |
| --- | --- | --- |
| `customerCopy` | WARNING | 27 suspicious rendered customer-copy terms |
| `genericSeedLeakage` | WARNING | Generic seed leakage findings: 16 |
| `architecture` | PASS | Architecture scan found 28 layer findings and 0 feature dirs |
| `routeNavRole` | WARNING | Routes: 28, nav items: 25 |
| `deadSurfacePolicy` | PASS | Dead-surface policy references: 51 |
| `actionTraceability` | WARNING | Action traceability checked 3 actions |
| `featureWiring` | WARNING | Feature/media wiring checked 9 features |
| `mediaWiring` | WARNING | Feature/media wiring checked 9 features |
| `featureCompleteness` | PASS | Feature completeness mismatches: 0 |
| `specTraceability` | PASS | Spec artifacts present: 7/7 |
| `executiveChartRequired` | PASS | EXECUTIVE_CHART_REQUIRED evidence: 0 issue(s) |
| `buildTestEvidence` | PASS | Executed 1 optional commands |
| `visualQa` | MANUAL_REVIEW | Manual visual/product QA remains required |

## customerCopy

Status: **WARNING**

27 suspicious rendered customer-copy terms

### Evidence
- `{"file": "frontend/src/config/demoContent.ts", "line": 33, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ label: term('catalog', 'plural'), path: '/resources', description: t('home.exploreCatalogDescription'), module: 'catalog' }"}`
- `{"file": "frontend/src/config/demoContent.ts", "line": 50, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ label: term('catalog', 'plural'), path: '/admin/resources', description: t('admin.crudDescription'), permission: 'RESOURCE_MANAGE', capability: 'operations.workspace.view', modul"}`
- `{"file": "frontend/src/config/demoContent.ts", "line": 51, "renderedEvidence": true, "severity": "WARNING", "term": "CRUD", "text": "{ label: term('category', 'plural'), path: '/admin/categories', description: t('admin.crudDescription'), permission: 'CATEGORY_MANAGE', capability: 'system.manage', module: 'catego"}`
- `{"file": "frontend/src/config/demoContent.ts", "line": 54, "renderedEvidence": true, "severity": "WARNING", "term": "CRUD", "text": "{ label: term('order', 'plural'), path: '/admin/orders', description: t('admin.crudDescription'), permission: 'ORDER_MANAGE', capability: 'operations.workspace.view', module: 'orde"}`
- `{"file": "frontend/src/config/surfacePolicy.ts", "line": 47, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "'RESOURCE_MANAGE',"}`
- `{"file": "frontend/src/router/index.ts", "line": 8, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "import ResourcesView from '../views/user/ResourcesView.vue'"}`
- `{"file": "frontend/src/router/index.ts", "line": 10, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "import ResourceDetailView from '../views/user/ResourceDetailView.vue'"}`
- `{"file": "frontend/src/router/index.ts", "line": 37, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ path: 'resources', component: ResourcesView, meta: { module: 'catalog' } },"}`
- `{"file": "frontend/src/router/index.ts", "line": 38, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ path: 'resources/:id', component: ResourceDetailView, meta: { module: 'catalog' } },"}`
- `{"file": "frontend/src/router/index.ts", "line": 55, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "{ path: 'resources', component: AdminTableView, props: { module: 'resources' }, meta: { permission: 'RESOURCE_MANAGE', module: 'catalog' } },"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 4, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../api/http'"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 16, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { pageContent, apiMessage } from '../utils/presentation'"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 26, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const resources = ref<any[]>([])"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 43, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const [bannerRes, announcementRes, resourceRes, postRes] = await Promise.all(["}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 44, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "needsBanners.value ? http.get<any, any>('/api/public/banners') : Promise.resolve({ data: [] }),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 45, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "needsAnnouncements.value ? http.get<any, any>('/api/public/announcements', { params: { size: 3, sort: 'createdAt,desc' } }) : Promise.resolve({ data: { content: [] } }),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 46, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "needsCatalog.value ? http.get<any, any>('/api/public/resources', { params: { size: 6 } }) : Promise.resolve({ data: { content: [] } }),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 47, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "needsForum.value ? http.get<any, any>('/api/forum/posts', { params: { size: 3, sort: 'createdAt,desc' } }) : Promise.resolve({ data: { content: [] } })"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 51, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "resources.value = pageContent(resourceRes.data)"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 55, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "...(mediaEnabled(dna.media.catalog) ? resources.value.map(async (item) => [`RESOURCE:${item.id}:COVER`, await listPublicMedia('RESOURCE', item.id, 'COVER').catch(() => [])] as cons"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 56, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "...(dna.media.catalog === 'high' || dna.media.catalog === 'very-high' ? resources.value.map(async (item) => [`RESOURCE:${item.id}:GALLERY`, await listPublicMedia('RESOURCE', item.i"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 61, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "error.value = apiMessage(e)"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 66, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "function resourceImage(resource: any) {"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 67, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "return firstImage([...(media.value[`RESOURCE:${resource.id}:COVER`] || []), ...(media.value[`RESOURCE:${resource.id}:GALLERY`] || [])])"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 82, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const categories = computed(() => Array.from(new Set(resources.value.map((item) => item.category).filter(Boolean))).slice(0, 6))"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 83, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const featured = computed(() => resources.value.slice(0, dna.homepage.archetype === 'PREMIUM_VISUAL' ? 4 : 3))"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 101, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<HeroSection :variant=\"dna.homepage.hero\" :title=\"t('app.name', appMeta.name)\" :description=\"t('app.subtitle', appMeta.subtitle)\" :cta=\"t('home.browseCatalog')\" @cta=\"router.push('"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 113, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<QuickActionCard :title=\"t('home.exploreCatalog')\" :description=\"t('home.exploreCatalogDescription')\" :action=\"t('home.browse')\" @click=\"router.push('/resources')\" />"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 120, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<div class=\"search-discovery\"><el-input :placeholder=\"term('catalog', 'plural')\" @keyup.enter=\"router.push('/resources')\" /><el-button type=\"primary\" @click=\"router.push('/resource"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 125, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<EntityCard v-for=\"r in featured\" :key=\"r.id\" :entity=\"{ ...r, rate: t('home.configuredRate'), availability: `${r.availableQuantity} / ${r.totalQuantity} ${t('home.available')}` }\""}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 127, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<img v-if=\"resourceImage(r) && mediaEnabled(dna.media.catalog)\" class=\"hero-image\" :src=\"resourceImage(r)?.publicUrl\" :alt=\"resourceImage(r)?.altText || r.name\" />"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 167, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<article class=\"stat-card\"><span>{{ term('catalog', 'plural') }}</span><strong>{{ resources.length }}</strong></article>"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 6, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../api/http'"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 9, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { apiMessage } from '../utils/presentation'"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 22, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e: any) { ElMessage.error(apiMessage(e) || t('auth.loginFailed')) }"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 27, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post('/api/auth/register', register)"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 32, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e: any) { ElMessage.error(apiMessage(e) || t('auth.registrationFailed')) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 4, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../../api/http'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 13, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { apiMessage, pageContent, pageTotal } from '../../utils/presentation'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 31, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "users: { title: t('admin.users'), url: '/api/admin/users', fields: ['id', 'username', 'email', 'displayName', 'enabled', 'roles'], create: ['username', 'email', 'displayName', 'pas"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 32, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "categories: { title: term('category', 'plural'), url: '/api/categories', fields: ['id', 'name', 'status', 'sortOrder', 'description'], create: ['name', 'description', 'status', 'so"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 33, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "resources: { title: term('catalog', 'plural'), url: '/api/resources', fields: ['id', 'name', 'category', 'summary', 'status', 'displayPrice', 'capacity', 'stock', 'availableQuantit"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 34, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "bookings: { title: term('reservation', 'plural'), url: '/api/bookings', fields: ['id', 'user.username', 'resource.name', 'status', 'startTime', 'endTime'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 35, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "tasks: { title: term('task', 'plural'), url: '/api/tasks', fields: ['id', 'type', 'title', 'assignee.username', 'priority', 'status', 'scheduledAt', 'dueAt'], create: ['type', 'tit"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 36, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "orders: { title: term('order', 'plural'), url: '/api/orders', fields: ['id', 'orderNumber', 'user.username', 'paymentStatus', 'businessStatus', 'totalAmount'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 37, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "reviews: { title: term('review', 'plural'), url: '/api/reviews/moderation', fields: ['id', 'owner.username', 'targetType', 'targetId', 'rating', 'status', 'text'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 38, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "feedback: { title: term('feedback'), url: '/api/feedback', fields: ['id', 'user.username', 'subject', 'status', 'reply'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 39, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "content: { title: t('admin.content'), url: '/api/content/announcements', fields: ['id', 'title', 'published', 'createdAt'], create: ['title', 'content', 'published'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 40, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "banners: { title: t('admin.banners'), url: '/api/content/banners', fields: ['id', 'title', 'linkUrl', 'sortOrder', 'enabled'], create: ['title', 'linkUrl', 'sortOrder', 'enabled'] "}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 41, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "notifications: { title: term('notification', 'plural'), url: '/api/notifications', fields: ['id', 'type', 'title', 'user.username', 'read', 'relatedEntityType', 'createdAt'] }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 47, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "'user.username': t('admin.user'), 'resource.name': t('admin.resource'), startTime: t('admin.startTime'), endTime: t('admin.endTime'),"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 65, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "error.value = apiMessage(e)"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 73, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (!row && props.module === 'resources') Object.assign(form, { status: 'ACTIVE', totalQuantity: 1, availableQuantity: 1 })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 83, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (props.module === 'resources' && !payload.status) payload.status = 'ACTIVE'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 91, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (form.id && ['resources','users','categories'].includes(props.module)) res = await http.put<any, any>(`${config.value.url}/${form.id}`, payload)"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 99, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (!['resources', 'content', 'banners'].includes(props.module)) dialog.value = false"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 101, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 108, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 112, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post(`/api/bookings/${row.id}/${approveValue ? 'approve' : 'reject'}`, { note: actionNote.value || (approveValue ? t('actions.approve') : t('actions.reject')) })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 115, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 118, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/bookings/${row.id}/${action}`, { note: actionNote.value || action }); actionNote.value = ''; await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 119, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 122, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/rentals/${row.id}/status/${status}`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 123, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 126, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/orders/${row.id}/pay-demo`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 127, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 130, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/orders/${row.id}/${action}`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 131, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 134, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/tasks/${row.id}/${action}`, action === 'issue' ? { note: 'Issue reviewed by admin' } : {}); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 135, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 138, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/reviews/${row.id}/moderate`, { status }); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 139, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 143, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post(`/api/feedback/${row.id}/reply`, { status: form.status || 'RESOLVED', reply: form.reply || t('actions.reply') })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 146, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 150, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (props.module === 'resources') return 'RESOURCE'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 163, "renderedEvidence": true, "severity": "WARNING", "term": "CRUD", "text": "<PageHeader :title=\"config.title\" :description=\"t('admin.crudDescription')\" :action-label=\"config.create ? t('actions.create') : undefined\" @action=\"openCreate\" />"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 177, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<el-button v-if=\"['resources','categories','content','banners'].includes(module)\" size=\"small\" type=\"danger\" @click=\"remove(row)\">{{ t('actions.delete') }}</el-button>"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 215, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<EntityMediaEditor ref=\"coverEditor\" owner-type=\"RESOURCE\" :owner-id=\"form.id\" slot-name=\"COVER\" :title=\"t('media.coverImage')\" :description=\"t('media.boundToRecord')\" />"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 216, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<EntityMediaEditor ref=\"galleryEditor\" owner-type=\"RESOURCE\" :owner-id=\"form.id\" slot-name=\"GALLERY\" :title=\"t('media.gallery')\" :description=\"t('media.boundToRecord')\" multiple />"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 227, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<p v-if=\"!form.id && ['resources', 'content', 'banners'].includes(module)\" class=\"card-meta\">{{ t('media.saveFirst') }}</p>"}`

## genericSeedLeakage

Status: **WARNING**

Generic seed leakage findings: 16

### Evidence
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Shared Equipment Kit", "line": 6, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "name='Shared Equipment Kit',"}`
- `{"file": "backend/src/main/resources/db/migration/V7__canonicalize_catalog_copy.sql", "label": "Shared Equipment Kit", "line": 3, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Shared Equipment Kit';"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Flexible Service Space", "line": 15, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "name='Flexible Service Space',"}`
- `{"file": "backend/src/main/resources/db/migration/V7__canonicalize_catalog_copy.sql", "label": "Flexible Service Space", "line": 7, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Flexible Service Space';"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Guided Service Session", "line": 24, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "select 'Guided Service Session','Service','A service-oriented resource for testing orders, rentals, booking queues, and user activity history.',null,'ACTIVE',6,5,now(6),now(6)"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Guided Service Session", "line": 25, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where not exists (select 1 from resources where name='Guided Service Session');"}`
- `{"file": "backend/src/main/resources/db/migration/V7__canonicalize_catalog_copy.sql", "label": "Guided Service Session", "line": 11, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Guided Service Session';"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Demo Resource A", "line": 12, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Demo Resource A';"}`
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Demo Resource A", "line": 41, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Demo Resource A','Equipment','Reusable example resource that can become equipment, room, venue, service asset, or inventory item.','/sample/resource-a.jpg','ACTIVE',10,8,now(6),n"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Demo Resource B", "line": 21, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Demo Resource B';"}`
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Demo Resource B", "line": 42, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Demo Resource B','Venue','Second resource used by booking, rental, order, and dashboard examples.','/sample/resource-b.jpg','ACTIVE',3,3,now(6),now(6));"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Reusable Operations Template", "line": 35, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "update banners set image_url='', title='Comprehensive Operations Platform' where title='Reusable Operations Template';"}`
- `{"file": "backend/src/main/resources/db/migration/V6__canonicalize_reference_copy.sql", "label": "Reusable Operations Template", "line": 26, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where title in ('Reusable Operations Template', 'Comprehensive Operations Platform');"}`
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Reusable Operations Template", "line": 48, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Reusable Operations Template','/sample/banner.jpg','/resources',1,1,now(6),now(6));"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Comprehensive Operations Platform", "line": 35, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "update banners set image_url='', title='Comprehensive Operations Platform' where title='Reusable Operations Template';"}`
- `{"file": "backend/src/main/resources/db/migration/V6__canonicalize_reference_copy.sql", "label": "Comprehensive Operations Platform", "line": 26, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where title in ('Reusable Operations Template', 'Comprehensive Operations Platform');"}`

## architecture

Status: **PASS**

Architecture scan found 28 layer findings and 0 feature dirs

### Evidence
- `{"file": "backend/src/main/java/com/example/ops/common/GlobalExceptionHandler.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CanonicalAliasController.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CatalogControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CategoryRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CommunityControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CompatibilityControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ContentControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/DashboardAnalyticsRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/DashboardRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/DemoMediaRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/Entities.java", "layers": ["ENTITY"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/IdentityControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/IdentityRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/MediaRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ModuleConfig.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/NotificationControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/NotificationRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/PublicControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/Repositories.java", "layers": ["REPOSITORY"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ReservationOrderControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ReviewControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ReviewRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/SecuritySupport.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/Services.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/TaskControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/TaskRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/UtilityMediaControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/WalletControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`

## routeNavRole

Status: **WARNING**

Routes: 28, nav items: 25

### Evidence
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "reservation.create.self", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 39, "path": "/account", "permission": "BOOKING_CREATE"}, "route": {"auth": true, "capability": "account.center.view", "file": "frontend/src/router/index.ts", "line": 39, "path": "account", "permission": "FEEDBACK_CREATE"}, "severity": "WARNING"}`
- `{"message": "Nav capability differs from route capability", "nav": {"capability": "reservation.create.self", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 39, "path": "/account", "permission": "BOOKING_CREATE"}, "route": {"auth": true, "capability": "account.center.view", "file": "frontend/src/router/index.ts", "line": 39, "path": "account", "permission": "FEEDBACK_CREATE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "task.execute.assigned", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 40, "path": "/tasks", "permission": "TASK_READ_ASSIGNED"}, "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 58, "path": "tasks", "permission": "CATEGORY_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "review.create.self", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 41, "path": "/reviews", "permission": "REVIEW_CREATE_OWN"}, "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 60, "path": "reviews", "permission": "TASK_READ_ALL"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "notification.read.self", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 42, "path": "/notifications", "permission": "NOTIFICATION_READ_OWN"}, "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 64, "path": "notifications", "permission": "ANNOUNCEMENT_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "account.center.view", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 43, "path": "/account", "permission": "WALLET_USE"}, "route": {"auth": true, "capability": "account.center.view", "file": "frontend/src/router/index.ts", "line": 39, "path": "account", "permission": "FEEDBACK_CREATE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "feedback.create.self", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 44, "path": "/feedback", "permission": "FEEDBACK_CREATE"}, "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 61, "path": "feedback", "permission": "ORDER_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"capability": "operations.workspace.view", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 78, "path": "/forum", "permission": "FORUM_MODERATE"}, "route": {"auth": true, "capability": "account.center.view", "file": "frontend/src/router/index.ts", "line": 41, "path": "forum", "permission": "FEEDBACK_CREATE"}, "severity": "WARNING"}`
- `{"message": "Nav capability differs from route capability", "nav": {"capability": "operations.workspace.view", "file": "frontend/src/config/demoContent.ts", "label": null, "line": 78, "path": "/forum", "permission": "FORUM_MODERATE"}, "route": {"auth": true, "capability": "account.center.view", "file": "frontend/src/router/index.ts", "line": 41, "path": "forum", "permission": "FEEDBACK_CREATE"}, "severity": "WARNING"}`
- `{"message": "Role-specific route lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 58, "path": "tasks", "permission": "CATEGORY_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Role-specific route lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 60, "path": "reviews", "permission": "TASK_READ_ALL"}, "severity": "WARNING"}`
- `{"message": "Role-specific route lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 61, "path": "feedback", "permission": "ORDER_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Role-specific route lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "route": {"auth": false, "capability": null, "file": "frontend/src/router/index.ts", "line": 64, "path": "notifications", "permission": "ANNOUNCEMENT_MANAGE"}, "severity": "WARNING"}`

## deadSurfacePolicy

Status: **PASS**

Dead-surface policy references: 51

### Evidence
- `{"file": "CANONICAL_CONVERSION_WORKFLOW_V1_STANDARDIZATION_REPORT.md"}`
- `{"file": "CANONICAL_MAPPER_V1_REPORT.md"}`
- `{"file": "CANONICAL_PRODUCT_PLANNER_V1_REPORT.md"}`
- `{"file": "CANONICAL_ROLE_SURFACE_UI_POLISH_UPSTREAM_REPORT.md"}`
- `{"file": "CONVERSION_AGENT_PROMPT.md"}`
- `{"file": "UI_CONVERSION_RULES.md"}`
- `{"file": "VISUAL_QA_CHECKLIST.md"}`
- `{"file": "config/role-capabilities.yaml"}`
- `{"file": "fixtures/valid-ski-v1/customer-build-spec.yaml"}`
- `{"file": "mapper/README.md"}`
- `{"file": "mapper/prompts/canonical-mapper-system.md"}`
- `{"file": "phases/02-mapping/README.md"}`
- `{"file": "phases/05-static-validation/README.md"}`
- `{"file": "phases/06-runtime-validation/README.md"}`
- `{"file": "requirement-workflow/CONVERSION_AGENT_PROMPT.md"}`
- `{"file": "requirement-workflow/fixtures/valid-ski-v1/customer-build-spec.yaml"}`
- `{"file": "requirement-workflow/mapper/README.md"}`
- `{"file": "requirement-workflow/mapper/prompts/canonical-mapper-system.md"}`
- `{"file": "requirement-workflow/phases/02-mapping/README.md"}`
- `{"file": "requirement-workflow/phases/05-static-validation/README.md"}`
- `{"file": "requirement-workflow/phases/06-runtime-validation/README.md"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/P4_REAL_MATERIALIZATION_ACCEPTANCE_1_REPORT.md"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/role-capability-matrix.yaml"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p2/role-capability-matrix.yaml"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/customer-build-spec.yaml"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.1-real-execution/conversion-validator/conversion-validation.json"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.1-real-execution/conversion-validator/conversion-validation.md"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.2-attempt5-real-execution/conversion-validator/conversion-validation.json"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.2-attempt5-real-execution/conversion-validator/conversion-validation.md"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.4-attempt7-real-execution/conversion-validator/conversion-validation.json"}`
- `{"file": "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.4-attempt7-real-execution/conversion-validator/conversion-validation.md"}`
- `{"file": "requirement-workflow/schemas/role-capability-matrix.schema.yaml"}`
- `{"file": "requirement-workflow/templates/ROLE_SURFACE_MATRIX.md"}`
- `{"file": "requirement-workflow/templates/productization/CONTEXTUAL_PRESENTATION_MAP.md"}`
- `{"file": "requirement-workflow/tools/README.md"}`
- `{"file": "requirement-workflow/workflow/canonical-conversion-v1.yaml"}`
- `{"file": "runs/pet-clinic-materialization-v1/P4_REAL_MATERIALIZATION_ACCEPTANCE_1_REPORT.md"}`
- `{"file": "runs/pet-clinic-materialization-v1/p2-v1.1/role-capability-matrix.yaml"}`
- `{"file": "runs/pet-clinic-materialization-v1/p2/role-capability-matrix.yaml"}`
- `{"file": "runs/pet-clinic-materialization-v1/p3-v1.1/customer-build-spec.yaml"}`

## actionTraceability

Status: **WARNING**

Action traceability checked 3 actions

### Evidence
- `{"action": "COMPLETE", "actionStatus": "COMPLETE_EVIDENCE", "evidence": {"endpoint": ["backend/src/main/java/com/example/ops/model/CanonicalAliasController.java", "backend/src/main/java/com/example/ops/model/ReservationOrderControllers.java", "backend/src/main/java/com/example/ops/model/TaskControllers.java"], "frontendCall": ["frontend/src/views/admin/AdminTableView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/ReviewsView.vue", "frontend/src/views/user/TaskWorkspaceView.vue"], "service": ["backend/src/main/java/com/example/ops/model/DemoMediaRuntime.java", "backend/src/main/java/com/example/ops/model/Entities.java", "backend/src/main/java/com/example/ops/model/ReviewRuntime.java", "backend/src/main/java/com/example/ops/model/Services.java", "backend/src/main/java/com/example/ops/model/TaskRuntime.java", "backend/src/test/java/com/example/ops/model/TemplateIntegrationTest.java"], "test": ["backend/src/test/java/com/example/ops/model/TemplateIntegrationTest.java"], "uiControl": ["frontend/src/views/admin/AdminTableView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/ReviewsView.vue", "frontend/src/views/user/TaskWorkspaceView.vue"]}}`
- `{"action": "CONFIRM_RETURN", "actionStatus": "MISSING", "evidence": {"endpoint": [], "frontendCall": [], "service": [], "test": [], "uiControl": []}}`
- `{"action": "CREATE", "actionStatus": "COMPLETE_EVIDENCE", "evidence": {"endpoint": ["backend/src/main/java/com/example/ops/model/CanonicalAliasController.java", "backend/src/main/java/com/example/ops/model/CatalogControllers.java", "backend/src/main/java/com/example/ops/model/CommunityControllers.java", "backend/src/main/java/com/example/ops/model/CompatibilityControllers.java", "backend/src/main/java/com/example/ops/model/IdentityControllers.java", "backend/src/main/java/com/example/ops/model/NotificationControllers.java", "backend/src/main/java/com/example/ops/model/ReservationOrderControllers.java", "backend/src/main/java/com/example/ops/model/ReviewControllers.java"], "frontendCall": ["frontend/src/components/ui/EntityMediaEditor.vue", "frontend/src/views/LoginView.vue", "frontend/src/views/admin/AdminTableView.vue", "frontend/src/views/admin/ReviewAdminView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/FeedbackView.vue", "frontend/src/views/user/ForumView.vue", "frontend/src/views/user/ResourceDetailView.vue"], "service": ["backend/src/main/java/com/example/ops/model/CatalogControllers.java", "backend/src/main/java/com/example/ops/model/CommunityControllers.java", "backend/src/main/java/com/example/ops/model/DashboardAnalyticsRuntime.java", "backend/src/main/java/com/example/ops/model/DashboardRuntime.java", "backend/src/main/java/com/example/ops/model/Entities.java", "backend/src/main/java/com/example/ops/model/IdentityRuntime.java", "backend/src/main/java/com/example/ops/model/MediaRuntime.java", "backend/src/main/java/com/example/ops/model/NotificationRuntime.java"], "test": ["backend/src/test/java/com/example/ops/model/TemplateIntegrationTest.java", "backend/src/test/resources/application-test.yml"], "uiControl": ["frontend/src/components/ui/EntityMediaEditor.vue", "frontend/src/views/HomeView.vue", "frontend/src/views/LoginView.vue", "frontend/src/views/admin/AdminTableView.vue", "frontend/src/views/admin/ReviewAdminView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/FeedbackView.vue", "frontend/src/views/user/ForumView.vue"]}}`

## featureWiring

Status: **WARNING**

Feature/media wiring checked 9 features

### Evidence
- `{"customerVisible": true, "feature": "announcement", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "ANNOUNCEMENT", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "banner", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "BANNER", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "feedback", "featureStatus": "PARTIAL", "ownerType": "FEEDBACK", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "FAIL", "renderFiles": ["frontend/src/views/user/FeedbackView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "forum_post", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "FORUM_POST", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/ForumView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "resource", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "RESOURCE", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue", "frontend/src/views/user/ResourceDetailView.vue", "frontend/src/views/user/ResourcesView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "review", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "REVIEW", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/ResourceDetailView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "task", "featureStatus": "PARTIAL", "ownerType": "TASK", "required": false, "stages": {"customerRender": "FAIL", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "FAIL", "renderFiles": [], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "user", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "USER", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/AccountCenterView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "venue", "featureStatus": "PARTIAL", "ownerType": "VENUE", "required": false, "stages": {"customerRender": "FAIL", "mediaApi": "PASS", "ownerBinding": "FAIL", "publicRead": "FAIL", "renderFiles": [], "slots": [], "uploadUi": "FAIL"}}`

## mediaWiring

Status: **WARNING**

Feature/media wiring checked 9 features

### Evidence
- `{"customerVisible": true, "feature": "announcement", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "ANNOUNCEMENT", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "banner", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "BANNER", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "feedback", "featureStatus": "PARTIAL", "ownerType": "FEEDBACK", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "FAIL", "renderFiles": ["frontend/src/views/user/FeedbackView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "forum_post", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "FORUM_POST", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/ForumView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "resource", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "RESOURCE", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/HomeView.vue", "frontend/src/views/user/ResourceDetailView.vue", "frontend/src/views/user/ResourcesView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "review", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "REVIEW", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/ResourceDetailView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": false, "feature": "task", "featureStatus": "PARTIAL", "ownerType": "TASK", "required": false, "stages": {"customerRender": "FAIL", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "FAIL", "renderFiles": [], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "user", "featureStatus": "COMPLETE_EVIDENCE", "ownerType": "USER", "required": false, "stages": {"customerRender": "PASS", "mediaApi": "PASS", "ownerBinding": "PASS", "publicRead": "PASS", "renderFiles": ["frontend/src/views/user/AccountCenterView.vue"], "slots": [], "uploadUi": "PASS"}}`
- `{"customerVisible": true, "feature": "venue", "featureStatus": "PARTIAL", "ownerType": "VENUE", "required": false, "stages": {"customerRender": "FAIL", "mediaApi": "PASS", "ownerBinding": "FAIL", "publicRead": "FAIL", "renderFiles": [], "slots": [], "uploadUi": "FAIL"}}`

## featureCompleteness

Status: **PASS**

Feature completeness mismatches: 0

## specTraceability

Status: **PASS**

Spec artifacts present: 7/7

## executiveChartRequired

Status: **PASS**

EXECUTIVE_CHART_REQUIRED evidence: 0 issue(s)

## buildTestEvidence

Status: **PASS**

Executed 1 optional commands

### Evidence
- `{"command": "docker compose ps", "cwd": "/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1", "exitCode": 0, "outputTail": "NAME                                     IMAGE                                  COMMAND                  SERVICE    CREATED         STATUS                   PORTS\ncanonical_business_template-backend-1    canonical_business_template-backend    \"java -jar /app/app.…\"   backend    2 minutes ago   Up 2 minutes (healthy)   0.0.0.0:8093->8080/tcp, [::]:8093->8080/tcp\ncanonical_business_template-frontend-1   canonical_business_template-frontend   \"/docker-entrypoint.…\"   frontend   2 minutes ago   Up 2 minutes             0.0.0.0:8094->80/tcp, [::]:8094->80/tcp\ncanonical_business_template-mysql-1      mysql:8.4                              \"docker-entrypoint.s…\"   mysql      2 minutes ago   Up 2 minutes (healthy)   3306/tcp, 33060/tcp\n"}`

## visualQa

Status: **MANUAL_REVIEW**

Manual visual/product QA remains required

### Evidence
- `{"item": "Homepage 5-second test", "status": "MANUAL_REVIEW"}`
- `{"item": "Dashboard metric type correctness", "status": "MANUAL_REVIEW"}`
- `{"item": "Account center composition", "status": "MANUAL_REVIEW"}`
- `{"item": "Operational workspace ergonomics", "status": "MANUAL_REVIEW"}`
- `{"item": "Media richness and placeholder quality", "status": "MANUAL_REVIEW"}`
- `{"item": "Mobile layout at narrow viewport", "status": "MANUAL_REVIEW"}`
- `{"item": "Duplicated CTA/nav semantics", "status": "MANUAL_REVIEW"}`

## Recommended Next Actions

- Resolve feature/media wiring failures where customer-visible write paths do not reach public render surfaces.
- Run manual visual QA; static validation cannot judge visual quality.
