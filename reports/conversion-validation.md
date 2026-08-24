# Conversion Validation Report

Validator version: `1`
Project: `/Users/liuchenghan/Desktop/canonical-business-template`
Overall status: **MANUAL_REVIEW_REQUIRED**

## Summary

| Area | Status | Summary |
| --- | --- | --- |
| `customerCopy` | WARNING | 31 suspicious rendered customer-copy terms |
| `genericSeedLeakage` | WARNING | Generic seed leakage findings: 16 |
| `architecture` | PASS | Architecture scan found 26 layer findings and 0 feature dirs |
| `routeNavRole` | WARNING | Routes: 26, nav items: 24 |
| `actionTraceability` | SKIPPED | No ROLE_ACTION_MATRIX.md actions parsed |
| `featureWiring` | WARNING | Feature/media wiring checked 9 features |
| `mediaWiring` | WARNING | Feature/media wiring checked 9 features |
| `featureCompleteness` | PASS | Feature completeness mismatches: 0 |
| `specTraceability` | SKIPPED | No spec path supplied |
| `buildTestEvidence` | PASS | Executed 1 optional commands |
| `visualQa` | MANUAL_REVIEW | Manual visual/product QA remains required |

## customerCopy

Status: **WARNING**

31 suspicious rendered customer-copy terms

### Evidence
- `{"file": "frontend/src/config/demoContent.ts", "line": 26, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ label: 'Catalog', path: '/resources', description: 'Browse customer-facing catalog listings', module: 'catalog' }"}`
- `{"file": "frontend/src/config/demoContent.ts", "line": 43, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ label: 'Catalog', path: '/admin/resources', description: 'Manage catalog records, categories, cover images, and galleries', permission: 'RESOURCE_MANAGE', module: 'catalog' },"}`
- `{"file": "frontend/src/router/index.ts", "line": 7, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "import ResourcesView from '../views/user/ResourcesView.vue'"}`
- `{"file": "frontend/src/router/index.ts", "line": 9, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "import ResourceDetailView from '../views/user/ResourceDetailView.vue'"}`
- `{"file": "frontend/src/router/index.ts", "line": 33, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ path: 'resources', component: ResourcesView, meta: { module: 'catalog' } },"}`
- `{"file": "frontend/src/router/index.ts", "line": 34, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "{ path: 'resources/:id', component: ResourceDetailView, meta: { module: 'catalog' } },"}`
- `{"file": "frontend/src/router/index.ts", "line": 51, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "{ path: 'resources', component: AdminTableView, props: { module: 'resources' }, meta: { permission: 'RESOURCE_MANAGE', module: 'catalog' } },"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 4, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../api/http'"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 14, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { pageContent, apiMessage } from '../utils/presentation'"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 19, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const resources = ref<any[]>([])"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 26, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "const [bannerRes, announcementRes, resourceRes, postRes] = await Promise.all(["}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 27, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "http.get<any, any>('/api/public/banners'),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 28, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "http.get<any, any>('/api/public/announcements', { params: { size: 3, sort: 'createdAt,desc' } }),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 29, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "http.get<any, any>('/api/public/resources', { params: { size: 3 } }),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 30, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "http.get<any, any>('/api/forum/posts', { params: { size: 3, sort: 'createdAt,desc' } })"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 34, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "resources.value = pageContent(resourceRes.data)"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 38, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "...resources.value.map(async (item) => [`RESOURCE:${item.id}:COVER`, await listPublicMedia('RESOURCE', item.id, 'COVER').catch(() => [])] as const),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 39, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "...resources.value.map(async (item) => [`RESOURCE:${item.id}:GALLERY`, await listPublicMedia('RESOURCE', item.id, 'GALLERY').catch(() => [])] as const),"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 44, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "error.value = apiMessage(e)"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 49, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "function resourceImage(resource: any) {"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 50, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "return firstImage([...(media.value[`RESOURCE:${resource.id}:COVER`] || []), ...(media.value[`RESOURCE:${resource.id}:GALLERY`] || [])])"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 59, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<HeroSection :title=\"appMeta.name\" :description=\"appMeta.subtitle\" cta=\"Browse Catalog\" @cta=\"router.push('/resources')\">"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 66, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<QuickActionCard title=\"Explore Catalog\" description=\"Browse persisted catalog items with availability.\" action=\"Browse\" @click=\"router.push('/resources')\" />"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 73, "renderedEvidence": true, "severity": "WARNING", "term": "MySQL", "text": "<SectionHeader title=\"Featured Catalog\" description=\"Real catalog records from MySQL.\" />"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 74, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<div v-if=\"resources.length\" class=\"entity-grid\">"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 75, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<EntityCard v-for=\"r in resources\" :key=\"r.id\" :entity=\"{ ...r, rate: 'Configured per conversion', availability: `${r.availableQuantity} / ${r.totalQuantity} available` }\" @action="}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 77, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<img v-if=\"resourceImage(r)\" class=\"hero-image\" :src=\"resourceImage(r)?.publicUrl\" :alt=\"resourceImage(r)?.altText || r.name\" />"}`
- `{"file": "frontend/src/views/HomeView.vue", "line": 83, "renderedEvidence": true, "severity": "WARNING", "term": "backend", "text": "<SectionHeader title=\"Announcements\" description=\"Published content from the backend.\" />"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 6, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../api/http'"}`
- `{"file": "frontend/src/views/LoginView.vue", "line": 20, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post('/api/auth/register', register)"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 4, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../../api/http'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 13, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { apiMessage, pageContent, pageTotal } from '../../utils/presentation'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 29, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "users: { title: 'Users', url: '/api/admin/users', fields: ['id', 'username', 'email', 'displayName', 'enabled', 'roles'], create: ['username', 'email', 'displayName', 'password'] }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 30, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "categories: { title: 'Categories', url: '/api/categories', fields: ['id', 'name', 'status', 'sortOrder', 'description'], create: ['name', 'description', 'status', 'sortOrder'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 31, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "resources: { title: 'Catalog', url: '/api/resources', fields: ['id', 'name', 'category', 'summary', 'status', 'displayPrice', 'capacity', 'stock', 'availableQuantity', 'totalQuanti"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 32, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "bookings: { title: 'Reservations', url: '/api/bookings', fields: ['id', 'user.username', 'resource.name', 'status', 'startTime', 'endTime'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 33, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "tasks: { title: 'Tasks', url: '/api/tasks', fields: ['id', 'type', 'title', 'assignee.username', 'priority', 'status', 'scheduledAt', 'dueAt'], create: ['type', 'title', 'descripti"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 34, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "orders: { title: 'Orders', url: '/api/orders', fields: ['id', 'orderNumber', 'user.username', 'paymentStatus', 'businessStatus', 'totalAmount'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 35, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "reviews: { title: 'Reviews', url: '/api/reviews/moderation', fields: ['id', 'owner.username', 'targetType', 'targetId', 'rating', 'status', 'text'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 36, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "feedback: { title: 'Feedback', url: '/api/feedback', fields: ['id', 'user.username', 'subject', 'status', 'reply'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 37, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "content: { title: 'Announcements', url: '/api/content/announcements', fields: ['id', 'title', 'published', 'createdAt'], create: ['title', 'content', 'published'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 38, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "banners: { title: 'Banners', url: '/api/content/banners', fields: ['id', 'title', 'linkUrl', 'sortOrder', 'enabled'], create: ['title', 'linkUrl', 'sortOrder', 'enabled'] },"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 39, "renderedEvidence": true, "severity": "WARNING", "term": "API", "text": "notifications: { title: 'Notifications', url: '/api/notifications', fields: ['id', 'type', 'title', 'user.username', 'read', 'relatedEntityType', 'createdAt'] }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 52, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "error.value = apiMessage(e)"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 60, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (!row && props.module === 'resources') Object.assign(form, { status: 'ACTIVE', totalQuantity: 1, availableQuantity: 1 })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 70, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (props.module === 'resources' && !payload.status) payload.status = 'ACTIVE'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 78, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (form.id && ['resources','users','categories'].includes(props.module)) res = await http.put<any, any>(`${config.value.url}/${form.id}`, payload)"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 86, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (!['resources', 'content', 'banners'].includes(props.module)) dialog.value = false"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 88, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 95, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 99, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post(`/api/bookings/${row.id}/${approveValue ? 'approve' : 'reject'}`, { note: actionNote.value || (approveValue ? 'Approved' : 'Rejected') })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 102, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 105, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/bookings/${row.id}/${action}`, { note: actionNote.value || action }); actionNote.value = ''; await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 106, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 109, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/rentals/${row.id}/status/${status}`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 110, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 113, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/orders/${row.id}/pay-demo`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 114, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 117, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/orders/${row.id}/${action}`); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 118, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 121, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/tasks/${row.id}/${action}`, action === 'issue' ? { note: 'Issue reviewed by admin' } : {}); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 122, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 125, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { await http.post(`/api/reviews/${row.id}/moderate`, { status }); await load() }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 126, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 130, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "await http.post(`/api/feedback/${row.id}/reply`, { status: form.status || 'RESOLVED', reply: form.reply || 'Reviewed by staff.' })"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 133, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "} catch (e) { ElMessage.error(apiMessage(e)) }"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 137, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "if (props.module === 'resources') return 'RESOURCE'"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 150, "renderedEvidence": true, "severity": "WARNING", "term": "CRUD", "text": "<PageHeader :title=\"config.title\" description=\"Standard CRUD surface: title, primary action, filters, structured table, drawer/dialog editing.\" :action-label=\"config.create ? 'Crea"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 164, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<el-button v-if=\"['resources','categories','content','banners'].includes(module)\" size=\"small\" type=\"danger\" @click=\"remove(row)\">Delete</el-button>"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 202, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<EntityMediaEditor ref=\"coverEditor\" owner-type=\"RESOURCE\" :owner-id=\"form.id\" slot-name=\"COVER\" title=\"Catalog cover\" description=\"Single image used on cards and detail pages.\" />"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 203, "renderedEvidence": true, "severity": "WARNING", "term": "Resource", "text": "<EntityMediaEditor ref=\"galleryEditor\" owner-type=\"RESOURCE\" :owner-id=\"form.id\" slot-name=\"GALLERY\" title=\"Catalog gallery\" description=\"Ordered supporting images for detail pages"}`
- `{"file": "frontend/src/views/admin/AdminTableView.vue", "line": 214, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "<p v-if=\"!form.id && ['resources', 'content', 'banners'].includes(module)\" class=\"card-meta\">Save the record to enable media upload and binding.</p>"}`
- `{"file": "frontend/src/views/admin/DashboardView.vue", "line": 3, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../../api/http'"}`
- `{"file": "frontend/src/views/admin/DashboardView.vue", "line": 10, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { apiMessage, labelize, money, shortDate } from '../../utils/presentation'"}`
- `{"file": "frontend/src/views/admin/DashboardView.vue", "line": 22, "renderedEvidence": false, "severity": "INFO", "term": "Resource", "text": "function rowTitle(row: any) { return row.title || row.name || row.orderNumber || row.subject || row.resource?.name || `Record #${row.id}` }"}`
- `{"file": "frontend/src/views/admin/DashboardView.vue", "line": 25, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "try { stats.value = (await http.get<any, any>('/api/admin/dashboard')).data }"}`
- `{"file": "frontend/src/views/admin/DashboardView.vue", "line": 26, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { error.value = apiMessage(e) }"}`
- `{"file": "frontend/src/views/admin/MediaAdminView.vue", "line": 4, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { http } from '../../api/http'"}`
- `{"file": "frontend/src/views/admin/MediaAdminView.vue", "line": 12, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "import { apiMessage, pageContent } from '../../utils/presentation'"}`
- `{"file": "frontend/src/views/admin/MediaAdminView.vue", "line": 29, "renderedEvidence": false, "severity": "INFO", "term": "API", "text": "catch (e) { error.value = apiMessage(e) }"}`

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
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Demo Resource A", "line": 39, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Demo Resource A','Equipment','Reusable example resource that can become equipment, room, venue, service asset, or inventory item.','/sample/resource-a.jpg','ACTIVE',10,8,now(6),n"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Demo Resource B", "line": 21, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where name='Demo Resource B';"}`
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Demo Resource B", "line": 40, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Demo Resource B','Venue','Second resource used by booking, rental, order, and dashboard examples.','/sample/resource-b.jpg','ACTIVE',3,3,now(6),now(6));"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Reusable Operations Template", "line": 35, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "update banners set image_url='', title='Comprehensive Operations Platform' where title='Reusable Operations Template';"}`
- `{"file": "backend/src/main/resources/db/migration/V6__canonicalize_reference_copy.sql", "label": "Reusable Operations Template", "line": 26, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where title in ('Reusable Operations Template', 'Comprehensive Operations Platform');"}`
- `{"file": "backend/src/main/resources/db/migration/V2__seed_template_data.sql", "label": "Reusable Operations Template", "line": 46, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "('Reusable Operations Template','/sample/banner.jpg','/resources',1,1,now(6),now(6));"}`
- `{"file": "backend/src/main/resources/db/migration/V4__golden_master_reference_data.sql", "label": "Comprehensive Operations Platform", "line": 35, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "update banners set image_url='', title='Comprehensive Operations Platform' where title='Reusable Operations Template';"}`
- `{"file": "backend/src/main/resources/db/migration/V6__canonicalize_reference_copy.sql", "label": "Comprehensive Operations Platform", "line": 26, "message": "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible", "severity": "WARNING", "text": "where title in ('Reusable Operations Template', 'Comprehensive Operations Platform');"}`

## architecture

Status: **PASS**

Architecture scan found 26 layer findings and 0 feature dirs

### Evidence
- `{"file": "backend/src/main/java/com/example/ops/common/GlobalExceptionHandler.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CanonicalAliasController.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CatalogControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CategoryRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CommunityControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/CompatibilityControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/ContentControllers.java", "layers": ["CONTROLLER"], "severity": "INFO", "status": "PASS"}`
- `{"file": "backend/src/main/java/com/example/ops/model/DashboardRuntime.java", "layers": ["SERVICE"], "severity": "INFO", "status": "PASS"}`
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

Routes: 26, nav items: 24

### Evidence
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Reservations", "line": 32, "path": "/account", "permission": "BOOKING_CREATE"}, "route": {"auth": true, "file": "frontend/src/router/index.ts", "line": 35, "path": "account", "permission": "TASK_READ_ASSIGNED"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Tasks", "line": 33, "path": "/tasks", "permission": "TASK_READ_ASSIGNED"}, "route": {"auth": false, "file": "frontend/src/router/index.ts", "line": 54, "path": "tasks", "permission": "CATEGORY_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Reviews", "line": 34, "path": "/reviews", "permission": "REVIEW_CREATE_OWN"}, "route": {"auth": false, "file": "frontend/src/router/index.ts", "line": 56, "path": "reviews", "permission": "TASK_READ_ALL"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Notifications", "line": 35, "path": "/notifications", "permission": "NOTIFICATION_READ_OWN"}, "route": {"auth": false, "file": "frontend/src/router/index.ts", "line": 60, "path": "notifications", "permission": "ANNOUNCEMENT_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Wallet", "line": 36, "path": "/account", "permission": "WALLET_USE"}, "route": {"auth": true, "file": "frontend/src/router/index.ts", "line": 35, "path": "account", "permission": "TASK_READ_ASSIGNED"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Support", "line": 37, "path": "/feedback", "permission": "FEEDBACK_CREATE"}, "route": {"auth": false, "file": "frontend/src/router/index.ts", "line": 57, "path": "feedback", "permission": "ORDER_MANAGE"}, "severity": "WARNING"}`
- `{"message": "Nav permission differs from route permission", "nav": {"file": "frontend/src/config/demoContent.ts", "label": "Forum Moderation", "line": 71, "path": "/forum", "permission": "FORUM_MODERATE"}, "route": {"auth": true, "file": "frontend/src/router/index.ts", "line": 37, "path": "forum", "permission": "TASK_READ_ASSIGNED"}, "severity": "WARNING"}`

## actionTraceability

Status: **SKIPPED**

No ROLE_ACTION_MATRIX.md actions parsed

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

Status: **SKIPPED**

No spec path supplied

## buildTestEvidence

Status: **PASS**

Executed 1 optional commands

### Evidence
- `{"command": "docker compose ps", "cwd": "/Users/liuchenghan/Desktop/canonical-business-template", "exitCode": 0, "outputTail": "NAME                                     IMAGE                                  COMMAND                  SERVICE    CREATED              STATUS                        PORTS\ncanonical_business_template-backend-1    canonical_business_template-backend    \"java -jar /app/app.…\"   backend    About a minute ago   Up About a minute (healthy)   0.0.0.0:8093->8080/tcp, [::]:8093->8080/tcp\ncanonical_business_template-frontend-1   canonical_business_template-frontend   \"/docker-entrypoint.…\"   frontend   About a minute ago   Up 51 seconds                 0.0.0.0:8094->80/tcp, [::]:8094->80/tcp\ncanonical_business_template-mysql-1      mysql:8.4                              \"docker-entrypoint.s…\"   mysql      9 minutes ago        Up 8 minutes (healthy)        3306/tcp, 33060/tcp\n"}`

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
