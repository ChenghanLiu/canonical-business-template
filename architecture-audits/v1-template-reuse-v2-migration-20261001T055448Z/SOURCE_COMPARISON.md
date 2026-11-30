# Static Source Comparison

Same relative paths + SHA256 exact bytes; difflib line/token sequence ratios for changed focus files. Ratios are not visual quality scores.

CURRENT canonical source, not reconstructed historical version; subsequent canonical changes can reduce matches.

Pet clinic snapshot predates final repairs; A8 accepted functionality is not proof of aesthetic quality; B14 is explicitly not accepted. No customer runtime executed.

| Sample | Source files | Shared canonical paths | Exact byte matches |
| --- | ---: | ---: | ---: |
| pet-clinic-copy-conversion | 118 | 68 | 60 |
| a8-blackbox-accepted | 3 | 0 | 0 |
| b14-blackbox-not-accepted | 3 | 0 | 0 |
| factory-v2-starter | 44 | 36 | 22 |
| factory-v2-canonical-reference | 12 | 12 | 12 |
| factory-v2-before-finisher | 42 | 36 | 19 |
| factory-v2-finisher-v3-source-not-render-validated | 48 | 36 | 19 |

## pet-clinic-copy-conversion

Source: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-clean-benchmark-acceptance/archived-target-before-clean-restore-20260826T222353Z/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | True | False | 0.9346 |
| config/uiDna.ts | True | True | 1.0 |
| layouts/PublicLayout.vue | True | True | 1.0 |
| layouts/AdminLayout.vue | True | True | 1.0 |
| components/ui/AppHeader.vue | True | False | 0.9265 |
| components/ui/HeroSection.vue | True | True | 1.0 |
| components/ui/MegaMenu.vue | True | True | 1.0 |
| views/HomeView.vue | True | True | 1.0 |
| views/user/ResourcesView.vue | True | True | 1.0 |
| views/user/ResourceDetailView.vue | True | True | 1.0 |
| views/user/FeedbackView.vue | True | True | 1.0 |
| views/user/TaskWorkspaceView.vue | True | True | 1.0 |
| views/admin/DashboardView.vue | True | True | 1.0 |
| views/admin/AdminTableView.vue | True | True | 1.0 |
| views/LoginView.vue | True | True | 1.0 |

## a8-blackbox-accepted

Source: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a8-20260905T072800Z/customer/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | False | - | - |
| config/uiDna.ts | False | - | - |
| layouts/PublicLayout.vue | False | - | - |
| layouts/AdminLayout.vue | False | - | - |
| components/ui/AppHeader.vue | False | - | - |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | False | - | - |
| views/HomeView.vue | False | - | - |
| views/user/ResourcesView.vue | False | - | - |
| views/user/ResourceDetailView.vue | False | - | - |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | False | - | - |
| views/admin/DashboardView.vue | False | - | - |
| views/admin/AdminTableView.vue | False | - | - |
| views/LoginView.vue | False | - | - |

## b14-blackbox-not-accepted

Source: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-b14-rich-demo-chinese-20260906T083258Z/customer/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | False | - | - |
| config/uiDna.ts | False | - | - |
| layouts/PublicLayout.vue | False | - | - |
| layouts/AdminLayout.vue | False | - | - |
| components/ui/AppHeader.vue | False | - | - |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | False | - | - |
| views/HomeView.vue | False | - | - |
| views/user/ResourcesView.vue | False | - | - |
| views/user/ResourceDetailView.vue | False | - | - |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | False | - | - |
| views/admin/DashboardView.vue | False | - | - |
| views/admin/AdminTableView.vue | False | - | - |
| views/LoginView.vue | False | - | - |

## factory-v2-starter

Source: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | True | False | 0.9728 |
| config/uiDna.ts | True | False | 0.4024 |
| layouts/PublicLayout.vue | True | True | 1.0 |
| layouts/AdminLayout.vue | False | - | - |
| components/ui/AppHeader.vue | True | False | 0.3093 |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | True | False | 0.9371 |
| views/HomeView.vue | False | - | - |
| views/user/ResourcesView.vue | False | - | - |
| views/user/ResourceDetailView.vue | False | - | - |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | False | - | - |
| views/admin/DashboardView.vue | False | - | - |
| views/admin/AdminTableView.vue | False | - | - |
| views/LoginView.vue | True | False | 0.1212 |

## factory-v2-canonical-reference

Source: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/starter/docs/ui-reference/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | False | - | - |
| config/uiDna.ts | False | - | - |
| layouts/PublicLayout.vue | True | True | 1.0 |
| layouts/AdminLayout.vue | True | True | 1.0 |
| components/ui/AppHeader.vue | False | - | - |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | False | - | - |
| views/HomeView.vue | True | True | 1.0 |
| views/user/ResourcesView.vue | True | True | 1.0 |
| views/user/ResourceDetailView.vue | True | True | 1.0 |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | True | True | 1.0 |
| views/admin/DashboardView.vue | True | True | 1.0 |
| views/admin/AdminTableView.vue | True | True | 1.0 |
| views/LoginView.vue | True | True | 1.0 |

## factory-v2-before-finisher

Source: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/runs/charging-gpt-61-sol-20260930T225754Z-CFE4F2BC-4DD1-4766-8AA1-63C1A72CC590/source/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | True | False | 0.9624 |
| config/uiDna.ts | True | False | 0.4024 |
| layouts/PublicLayout.vue | True | True | 1.0 |
| layouts/AdminLayout.vue | False | - | - |
| components/ui/AppHeader.vue | True | False | 0.3061 |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | True | False | 0.9371 |
| views/HomeView.vue | False | - | - |
| views/user/ResourcesView.vue | False | - | - |
| views/user/ResourceDetailView.vue | False | - | - |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | False | - | - |
| views/admin/DashboardView.vue | False | - | - |
| views/admin/AdminTableView.vue | False | - | - |
| views/LoginView.vue | True | False | 0.1111 |

## factory-v2-finisher-v3-source-not-render-validated

Source: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/runs/product-finisher-charging-v3-20261001T045233Z/source/frontend/src`

| Focus file | Present | Exact bytes | Line sequence ratio |
| --- | --- | --- | --- |
| styles.css | True | False | 0.8764 |
| config/uiDna.ts | True | False | 0.4024 |
| layouts/PublicLayout.vue | True | True | 1.0 |
| layouts/AdminLayout.vue | False | - | - |
| components/ui/AppHeader.vue | True | False | 0.3061 |
| components/ui/HeroSection.vue | False | - | - |
| components/ui/MegaMenu.vue | True | False | 0.9371 |
| views/HomeView.vue | False | - | - |
| views/user/ResourcesView.vue | False | - | - |
| views/user/ResourceDetailView.vue | False | - | - |
| views/user/FeedbackView.vue | False | - | - |
| views/user/TaskWorkspaceView.vue | False | - | - |
| views/admin/DashboardView.vue | False | - | - |
| views/admin/AdminTableView.vue | False | - | - |
| views/LoginView.vue | True | False | 0.1087 |
