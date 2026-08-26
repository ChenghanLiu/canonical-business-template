package com.example.ops.model;

import com.example.ops.OpsTemplateApplication;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.nio.file.Path;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest(classes = OpsTemplateApplication.class)
@AutoConfigureMockMvc
@ActiveProfiles("test")
class TemplateIntegrationTest {
    @Autowired MockMvc mvc;
    @Autowired UserRepo users;
    @Autowired RoleRepo roles;
    @Autowired PermissionRepo permissions;
    @Autowired ResourceRepo resources;
    @Autowired CategoryRepo categories;
    @Autowired BookingRepo bookings;
    @Autowired ReservationStatusHistoryRepo reservationHistory;
    @Autowired TaskRepo tasks;
    @Autowired NotificationRepo notifications;
    @Autowired ReviewRepo reviews;
    @Autowired OrderRepo orders;
    @Autowired FeedbackRepo feedback;
    @Autowired BannerRepo banners;
    @Autowired AnnouncementRepo announcements;
    @Autowired MediaAssetRepo media;
    @Autowired ForumPostRepo posts;
    @Autowired PasswordEncoder encoder;
    @Autowired DemoMediaSeeder demoMediaSeeder;
    @Autowired DashboardAnalyticsService analytics;

    @BeforeEach
    void setup() {
        seed("USER_READ", "RESOURCE_READ", "RESOURCE_MANAGE", "BOOKING_CREATE", "BOOKING_READ_OWN", "BOOKING_READ_ALL", "BOOKING_APPROVE", "ORDER_CREATE", "ORDER_MANAGE", "RENTAL_CREATE", "RENTAL_MANAGE", "WALLET_USE", "FORUM_POST", "FORUM_MODERATE", "FEEDBACK_CREATE", "FEEDBACK_MANAGE", "ANNOUNCEMENT_MANAGE", "BANNER_MANAGE", "MEDIA_MANAGE", "USER_MANAGE", "DASHBOARD_READ", "CATEGORY_READ", "CATEGORY_MANAGE", "TASK_CREATE", "TASK_ASSIGN", "TASK_READ_ASSIGNED", "TASK_READ_ALL", "TASK_START_ASSIGNED", "TASK_COMPLETE_ASSIGNED", "TASK_CANCEL", "TASK_MANAGE", "REVIEW_CREATE_OWN", "REVIEW_MODERATE", "NOTIFICATION_READ_OWN");
    }

    void seed(String... permissionCodes) {
        for (String code : permissionCodes) {
            permissions.findByCode(code).orElseGet(() -> {
                Permission p = new Permission(); p.code = code; p.description = code; return permissions.save(p);
            });
        }
        Role ar = roles.findByCode("ADMIN").orElseGet(() -> {
            Role role = new Role(); role.code = "ADMIN"; role.name = "Admin"; return role;
        });
        if (ar.id == null) {
            for (String code : Set.of("USER_READ", "USER_MANAGE", "RESOURCE_READ", "RESOURCE_MANAGE", "BOOKING_READ_ALL", "BOOKING_APPROVE", "ORDER_MANAGE", "RENTAL_MANAGE", "FORUM_MODERATE", "FEEDBACK_MANAGE", "ANNOUNCEMENT_MANAGE", "BANNER_MANAGE", "DASHBOARD_READ", "CATEGORY_READ", "CATEGORY_MANAGE", "TASK_CREATE", "TASK_ASSIGN", "TASK_READ_ALL", "TASK_CANCEL", "TASK_MANAGE", "REVIEW_MODERATE", "MEDIA_MANAGE")) {
                ar.permissions.add(permissions.findByCode(code).orElseThrow());
            }
            roles.save(ar);
        }
        Role ur = roles.findByCode("USER").orElseGet(() -> {
            Role role = new Role(); role.code = "USER"; role.name = "User"; return role;
        });
        if (ur.id == null) {
            for (String code : Set.of("RESOURCE_READ", "CATEGORY_READ", "BOOKING_CREATE", "BOOKING_READ_OWN", "ORDER_CREATE", "RENTAL_CREATE", "WALLET_USE", "FORUM_POST", "FEEDBACK_CREATE", "REVIEW_CREATE_OWN", "NOTIFICATION_READ_OWN", "TASK_READ_ASSIGNED", "TASK_START_ASSIGNED", "TASK_COMPLETE_ASSIGNED")) {
                ur.permissions.add(permissions.findByCode(code).orElseThrow());
            }
            roles.save(ur);
        }
        if (users.findByUsername("admin").isEmpty()) {
            User admin = new User(); admin.username = "admin"; admin.email = "admin@test.local"; admin.displayName = "Admin"; admin.passwordHash = encoder.encode("admin123"); admin.roles.add(ar); users.save(admin);
        }
        if (users.findByUsername("user").isEmpty()) {
            User user = new User(); user.username = "user"; user.email = "user@test.local"; user.displayName = "User"; user.passwordHash = encoder.encode("user123"); user.roles.add(ur); users.save(user);
        }
        if (users.findByUsername("other").isEmpty()) {
            User other = new User(); other.username = "other"; other.email = "other@test.local"; other.displayName = "Other User"; other.passwordHash = encoder.encode("other123"); other.roles.add(ur); users.save(other);
        }
        if (resources.findAll().stream().noneMatch(resource -> "Room A".equals(resource.name))) {
            ManagedResource r = new ManagedResource(); r.name = "Room A"; r.category = "Room"; r.totalQuantity = 1; r.availableQuantity = 1; resources.save(r);
        }
    }

    String token(String username, String password) throws Exception {
        String json = """
                {"username":"%s","password":"%s"}
                """.formatted(username, password);
        String body = mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.token").exists()).andReturn().getResponse().getContentAsString();
        return body.replaceAll(".*\"token\":\"([^\"]+)\".*", "$1");
    }

    @Test
    void authAndProtectedCurrentUserWork() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(get("/api/auth/me").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.username").value("admin"));
    }

    @Test
    void authorizationBlocksAdminResourceCreateForPlainUser() throws Exception {
        String token = token("user", "user123");
        mvc.perform(post("/api/resources").header("Authorization", "Bearer " + token)
                        .contentType(MediaType.APPLICATION_JSON).content("{\"name\":\"X\",\"category\":\"Test\",\"totalQuantity\":1,\"availableQuantity\":1}"))
                .andExpect(status().isForbidden());
    }

    @Test
    void rbacMatrixDistinguishesAnonymousAndForbidden() throws Exception {
        String userToken = token("user", "user123");
        mvc.perform(get("/api/auth/me")).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/admin/dashboard").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/auth/me").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.username").value("user"));
        mvc.perform(get("/api/public/resources")).andExpect(status().isOk());
        mvc.perform(get("/api/forum/posts")).andExpect(status().isOk());
    }

    @Test
    void executiveDashboardAnalyticsUseRealRowsAndRespectModules() throws Exception {
        User user = users.findByUsername("user").orElseThrow();
        CustomerOrder order = new CustomerOrder();
        order.orderNumber = "ANALYTICS-" + System.nanoTime();
        order.user = user;
        order.totalAmount = new BigDecimal("42.35");
        order.businessStatus = Enums.BusinessStatus.PROCESSING;
        order.paymentStatus = Enums.PaymentStatus.PAID;
        orders.save(order);

        if (resources.findAll().stream().noneMatch(resource -> "Analytics active resource".equals(resource.name))) {
            ManagedResource active = new ManagedResource();
            active.name = "Analytics active resource";
            active.category = "Analytics";
            active.status = Enums.ResourceStatus.ACTIVE;
            active.totalQuantity = 2;
            active.availableQuantity = 2;
            resources.save(active);
        }
        if (resources.findAll().stream().noneMatch(resource -> "Analytics maintenance resource".equals(resource.name))) {
            ManagedResource maintenance = new ManagedResource();
            maintenance.name = "Analytics maintenance resource";
            maintenance.category = "Analytics";
            maintenance.status = Enums.ResourceStatus.MAINTENANCE;
            maintenance.totalQuantity = 1;
            maintenance.availableQuantity = 0;
            resources.save(maintenance);
        }

        DashboardAnalyticsView view = analytics.executiveAnalytics();
        assertFalse(view.empty());
        DashboardChartView trend = view.charts().stream().filter(chart -> "ordersAmountTrend".equals(chart.key())).findFirst().orElseThrow();
        assertEquals("TREND_CHART", trend.sectionType());
        assertEquals("AMOUNT_OVER_TIME", trend.metric());
        assertEquals(7, trend.labels().size());
        assertEquals(trend.labels().stream().sorted().toList(), trend.labels());
        assertEquals(7, trend.series().get(0).values().size());
        assertTrue(trend.series().get(0).values().stream().anyMatch(value -> value.compareTo(BigDecimal.ZERO) == 0));
        assertTrue(trend.series().get(0).values().stream().anyMatch(value -> value.compareTo(new BigDecimal("42.35")) >= 0));

        DashboardChartView statuses = view.charts().stream().filter(chart -> "catalogStatusDistribution".equals(chart.key())).findFirst().orElseThrow();
        Map<String, Long> expectedStatuses = resources.countByStatusGrouped().stream().collect(java.util.stream.Collectors.toMap(
                row -> String.valueOf(row[0]),
                row -> ((Number) row[1]).longValue()
        ));
        Map<String, Long> actualStatuses = statuses.data().stream().collect(java.util.stream.Collectors.toMap(
                DashboardChartPoint::key,
                point -> point.value().longValue()
        ));
        assertEquals(expectedStatuses, actualStatuses);

        DashboardChartView categories = view.charts().stream().filter(chart -> "catalogCategoryComparison".equals(chart.key())).findFirst().orElseThrow();
        assertTrue(categories.data().stream().anyMatch(point -> "Analytics".equals(point.key()) && point.value().longValue() >= 2));

        DashboardAnalyticsService disabled = new DashboardAnalyticsService(resources, bookings, orders, tasks, reviews, new ModuleConfigService("order,catalog,reservation,task,review"));
        assertTrue(disabled.executiveAnalytics().charts().isEmpty());

        String adminToken = token("admin", "admin123");
        String userToken = token("user", "user123");
        mvc.perform(get("/api/admin/dashboard").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/admin/dashboard").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.analytics.charts").isArray())
                .andExpect(jsonPath("$.data.analytics.charts[0].key").exists());
    }

    @Test
    void adminRoleDoesNotInheritSelfServiceOrAssignedWorkerSurfaces() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(get("/api/admin/dashboard").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk());
        mvc.perform(post("/api/bookings").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"resourceId":1,"startTime":"%s","endTime":"%s","amount":12.50,"notes":"admin self service blocked"}
                                """.formatted(Instant.now().plusSeconds(3600), Instant.now().plusSeconds(7200))))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/orders").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"items\":[{\"resourceId\":1,\"itemName\":\"Room A\",\"quantity\":1,\"unitPrice\":9.99}]}"))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/rentals").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"resourceId\":1,\"rentalStart\":\"2026-08-20T10:00:00Z\",\"expectedEnd\":\"2026-08-21T10:00:00Z\",\"rentalPrice\":20,\"deposit\":50}"))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/wallet").header("Authorization", "Bearer " + token))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/tasks/mine").header("Authorization", "Bearer " + token))
                .andExpect(status().isForbidden());
        mvc.perform(get("/api/notifications").header("Authorization", "Bearer " + token))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/forum/posts").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Admin self post\",\"content\":\"should be blocked\"}"))
                .andExpect(status().isForbidden());
    }

    @Test
    void adminCanCreateResource() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(post("/api/resources").header("Authorization", "Bearer " + token)
                        .contentType(MediaType.APPLICATION_JSON).content("{\"name\":\"Projector\",\"category\":\"Equipment\",\"totalQuantity\":2,\"availableQuantity\":2}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.name").value("Projector"));
    }

    @Test
    void bookingWorkflowSupportsCreateAndApproval() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");
        String json = """
                {"resourceId":1,"startTime":"%s","endTime":"%s","amount":12.50,"notes":"demo"}
                """.formatted(Instant.now().plusSeconds(3600), Instant.now().plusSeconds(7200));
        mvc.perform(post("/api/bookings").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("PENDING"));
        Long bookingId = bookings.findAll().stream().map(b -> b.id).max(Long::compareTo).orElseThrow();
        mvc.perform(post("/api/bookings/" + bookingId + "/approve").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"ok\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("APPROVED"));
    }

    @Test
    void orderRentalAndForumExamplesWork() throws Exception {
        String token = token("user", "user123");
        mvc.perform(post("/api/orders").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"items\":[{\"resourceId\":1,\"itemName\":\"Room A\",\"quantity\":1,\"unitPrice\":9.99}]}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.totalAmount").value(BigDecimal.valueOf(9.99)));
        mvc.perform(get("/api/orders/mine").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content[0].items[0].itemName").value("Room A"));
        mvc.perform(post("/api/wallet/recharge").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":30,\"note\":\"test\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.type").value("RECHARGE"));
        mvc.perform(post("/api/wallet/refund").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":5,\"note\":\"test\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.type").value("REFUND"));
        mvc.perform(post("/api/rentals").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"resourceId\":1,\"rentalStart\":\"2026-08-20T10:00:00Z\",\"expectedEnd\":\"2026-08-21T10:00:00Z\",\"rentalPrice\":20,\"deposit\":50}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("CREATED"));
        String adminToken = token("admin", "admin123");
        mvc.perform(post("/api/rentals/1/status/COMPLETED").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isBadRequest());
        mvc.perform(post("/api/forum/posts").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Hello\",\"content\":\"Reusable community post\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.title").value("Hello"));
    }

    @Test
    void feedbackAndContentManagementWork() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");
        mvc.perform(post("/api/feedback").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"subject\":\"Support\",\"message\":\"Please review this request\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.status").value("OPEN"));
        Long feedbackId = feedback.findAll().stream().map(f -> f.id).max(Long::compareTo).orElseThrow();
        mvc.perform(post("/api/feedback/" + feedbackId + "/reply").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"status\":\"RESOLVED\",\"reply\":\"Reviewed\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.reply").value("Reviewed"));
        mvc.perform(post("/api/content/announcements").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Operational notice\",\"content\":\"Published reference content\",\"published\":true}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.published").value(true));
        mvc.perform(get("/api/public/announcements"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());
    }

    @Test
    void mediaMetadataLifecycleWorks() throws Exception {
        String token = token("admin", "admin123");
        MockMultipartFile file = new MockMultipartFile("file", "pixel.png", "image/png", new byte[] { 1, 2, 3 });
        mvc.perform(multipart("/api/media").file(file).header("Authorization", "Bearer " + token)
                        .param("ownerType", "RESOURCE").param("ownerId", "1").param("slotName", "GALLERY").param("altText", "Pixel"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.publicUrl").value(org.hamcrest.Matchers.containsString("/uploads/")));
        Long mediaId = media.findAll().stream().map(m -> m.id).max(Long::compareTo).orElseThrow();
        mvc.perform(put("/api/media/" + mediaId).header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"caption\":\"Cover image\",\"sortOrder\":2,\"cover\":true}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.cover").value(true));
        mvc.perform(get("/api/media").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());
    }

    @Test
    void mediaBindingRejectsUnauthorizedBusinessOwners() throws Exception {
        String token = token("user", "user123");
        MockMultipartFile file = new MockMultipartFile("file", "blocked.png", "image/png", new byte[] { 1, 2, 3 });
        mvc.perform(multipart("/api/media").file(file).header("Authorization", "Bearer " + token)
                        .param("ownerType", "RESOURCE").param("ownerId", "1").param("slotName", "COVER"))
                .andExpect(status().isForbidden());
    }

    @Test
    void mediaSingleCoverAndResourceCleanupWork() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(post("/api/resources").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Media cleanup resource\",\"category\":\"Equipment\",\"totalQuantity\":1,\"availableQuantity\":1}"))
                .andExpect(status().isOk());
        Long resourceId = resources.findAll().stream().filter(r -> "Media cleanup resource".equals(r.name)).map(r -> r.id).findFirst().orElseThrow();
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "cover-a.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + token).param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.cover").value(true));
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "cover-b.png", "image/png", new byte[] { 2 }))
                        .header("Authorization", "Bearer " + token).param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.cover").value(true));
        Assertions.assertEquals(1, media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("RESOURCE", resourceId, "COVER").size());
        mvc.perform(delete("/api/resources/" + resourceId).header("Authorization", "Bearer " + token)).andExpect(status().isOk());
        Assertions.assertTrue(media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc("RESOURCE", resourceId).isEmpty());
    }

    @Test
    void catalogCoverReplaceAndAdminSavePreserveResourceVisibility() throws Exception {
        String token = token("admin", "admin123");
        Category category = new Category();
        category.name = "Invariant Catalog";
        category.description = "Regression category";
        category.status = Enums.CategoryStatus.ACTIVE;
        categories.save(category);

        mvc.perform(post("/api/resources").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Visible catalog invariant\",\"categoryId\":" + category.id + ",\"category\":\"Invariant Catalog\",\"summary\":\"Keep visible\",\"description\":\"Resource must survive media and save\",\"status\":\"ACTIVE\",\"displayPrice\":42,\"capacity\":3,\"stock\":4,\"totalQuantity\":5,\"availableQuantity\":5}"))
                .andExpect(status().isOk());
        ManagedResource resource = resources.findAll().stream().filter(r -> "Visible catalog invariant".equals(r.name)).findFirst().orElseThrow();
        Long resourceId = resource.id;
        Assertions.assertEquals(category.id, resource.categoryRef.id);

        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "cover-a.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + token).param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk());
        Long coverA = media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("RESOURCE", resourceId, "COVER").getFirst().id;
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "cover-b.png", "image/png", new byte[] { 2 }))
                        .header("Authorization", "Bearer " + token).param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk());

        ManagedResource afterReplace = resources.findById(resourceId).orElseThrow();
        Assertions.assertEquals(category.id, afterReplace.categoryRef.id);
        Assertions.assertEquals("Invariant Catalog", afterReplace.category);
        Assertions.assertEquals(Enums.ResourceStatus.ACTIVE, afterReplace.status);
        Assertions.assertEquals("Visible catalog invariant", afterReplace.name);
        Assertions.assertEquals("Keep visible", afterReplace.summary);
        Assertions.assertEquals(0, BigDecimal.valueOf(42).compareTo(afterReplace.displayPrice));
        Assertions.assertEquals(3, afterReplace.capacity);
        Assertions.assertEquals(4, afterReplace.stock);
        Assertions.assertEquals(5, afterReplace.totalQuantity);
        Assertions.assertEquals(5, afterReplace.availableQuantity);
        Assertions.assertTrue(media.findById(coverA).isEmpty());
        var covers = media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("RESOURCE", resourceId, "COVER");
        Assertions.assertEquals(1, covers.size());
        Assertions.assertEquals("cover-b.png", covers.getFirst().originalName);

        mvc.perform(put("/api/resources/" + resourceId).header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"id\":" + resourceId + ",\"name\":\"Visible catalog invariant\",\"category\":\"Invariant Catalog\",\"summary\":\"Keep visible\",\"description\":\"Resource must survive media and save\",\"status\":\"ACTIVE\",\"displayPrice\":42,\"capacity\":3,\"stock\":4,\"totalQuantity\":5,\"availableQuantity\":5}"))
                .andExpect(status().isOk());
        ManagedResource afterAdminSave = resources.findById(resourceId).orElseThrow();
        Assertions.assertEquals(category.id, afterAdminSave.categoryRef.id);
        Assertions.assertEquals("Invariant Catalog", afterAdminSave.category);
        Assertions.assertEquals(Enums.ResourceStatus.ACTIVE, afterAdminSave.status);
        Assertions.assertEquals("Visible catalog invariant", afterAdminSave.name);
        Assertions.assertEquals("Keep visible", afterAdminSave.summary);
        Assertions.assertEquals(0, BigDecimal.valueOf(42).compareTo(afterAdminSave.displayPrice));
        Assertions.assertEquals(3, afterAdminSave.capacity);
        Assertions.assertEquals(4, afterAdminSave.stock);
        Assertions.assertEquals(5, afterAdminSave.totalQuantity);
        Assertions.assertEquals(5, afterAdminSave.availableQuantity);
        Assertions.assertTrue(resources.search(null, null, org.springframework.data.domain.PageRequest.of(0, 100)).stream().anyMatch(r -> r.id.equals(resourceId)));

        mvc.perform(get("/api/resources").header("Authorization", "Bearer " + token).param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Visible catalog invariant")));
        mvc.perform(get("/api/public/resources").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Visible catalog invariant")));
        mvc.perform(get("/api/public/resources/" + resourceId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.name").value("Visible catalog invariant"))
                .andExpect(jsonPath("$.data.categoryRef.id").value(category.id));
        mvc.perform(get("/api/public/media").param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("cover-b.png")));

        mvc.perform(delete("/api/media/" + covers.getFirst().id).header("Authorization", "Bearer " + token))
                .andExpect(status().isOk());
        Assertions.assertTrue(resources.findById(resourceId).isPresent());
    }

    @Test
    void nullCategoryCatalogItemsRemainListableUnlessCategoryFilterExcludesThem() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(post("/api/resources").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Null category catalog invariant\",\"category\":\"Unassigned\",\"summary\":\"Still listable\",\"description\":\"No category relation\",\"status\":\"ACTIVE\",\"displayPrice\":12,\"totalQuantity\":1,\"availableQuantity\":1}"))
                .andExpect(status().isOk());
        ManagedResource resource = resources.findAll().stream().filter(r -> "Null category catalog invariant".equals(r.name)).findFirst().orElseThrow();
        Assertions.assertNull(resource.categoryRef);
        Assertions.assertEquals("Unassigned", resource.category);

        Assertions.assertTrue(resources.search(null, null, org.springframework.data.domain.PageRequest.of(0, 100)).stream().anyMatch(r -> r.id.equals(resource.id)));
        Assertions.assertTrue(resources.search("Null category", null, org.springframework.data.domain.PageRequest.of(0, 100)).stream().anyMatch(r -> r.id.equals(resource.id)));
        Assertions.assertTrue(resources.search(null, "Unassigned", org.springframework.data.domain.PageRequest.of(0, 100)).stream().anyMatch(r -> r.id.equals(resource.id)));
        Assertions.assertFalse(resources.search(null, "Other category", org.springframework.data.domain.PageRequest.of(0, 100)).stream().anyMatch(r -> r.id.equals(resource.id)));

        mvc.perform(get("/api/resources").header("Authorization", "Bearer " + token).param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Null category catalog invariant")));
        mvc.perform(get("/api/resources").header("Authorization", "Bearer " + token).param("q", "Null category").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Null category catalog invariant")));
        mvc.perform(get("/api/resources").header("Authorization", "Bearer " + token).param("category", "Other category").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.not(org.hamcrest.Matchers.containsString("Null category catalog invariant"))));
        mvc.perform(get("/api/public/resources").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Null category catalog invariant")));
        mvc.perform(get("/api/public/resources").param("q", "Null category").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Null category catalog invariant")));
        mvc.perform(get("/api/public/resources").param("category", "Other category").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.not(org.hamcrest.Matchers.containsString("Null category catalog invariant"))));
        mvc.perform(get("/api/public/resources/" + resource.id))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.name").value("Null category catalog invariant"));
    }

    @Test
    void publicResourceDetailReturnsNotFoundForMissingResource() throws Exception {
        mvc.perform(get("/api/public/resources/999999"))
                .andExpect(status().isNotFound());
    }

    @Test
    void mediaLibraryFiltersWithoutRequiringOwnerToExist() throws Exception {
        String token = token("admin", "admin123");
        MediaAsset asset = new MediaAsset();
        asset.fileName = "orphan.png";
        asset.originalName = "orphan.png";
        asset.storagePath = "orphan.png";
        asset.publicUrl = "/uploads/orphan.png";
        asset.mimeType = "image/png";
        asset.fileSize = 1;
        asset.ownerType = "RESOURCE";
        asset.ownerId = 9999L;
        asset.slotName = "GALLERY";
        media.save(asset);

        mvc.perform(get("/api/media").header("Authorization", "Bearer " + token)
                        .param("ownerType", "RESOURCE").param("ownerId", "9999"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content[0].ownerId").value(9999));
        Long mediaId = media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc("RESOURCE", 9999L).getFirst().id;
        mvc.perform(delete("/api/media/" + mediaId).header("Authorization", "Bearer " + token))
                .andExpect(status().isOk());
    }

    @Test
    void demoMediaSeederImportsRealAssetsAndPreservesCatalogVisibility() throws Exception {
        String token = token("admin", "admin123");
        Category category = categories.findByName("Equipment").orElseGet(() -> {
            Category c = new Category();
            c.name = "Equipment";
            c.description = "Reference category";
            c.status = Enums.CategoryStatus.ACTIVE;
            return categories.save(c);
        });
        ManagedResource resource = resources.findAll().stream().filter(r -> "Shared Equipment Kit".equals(r.name)).findFirst().orElseGet(() -> {
            ManagedResource r = new ManagedResource();
            r.name = "Shared Equipment Kit";
            r.category = "Equipment";
            r.categoryRef = category;
            r.summary = "Seed invariant";
            r.description = "Resource must retain business fields while media binds.";
            r.status = Enums.ResourceStatus.ACTIVE;
            r.displayPrice = BigDecimal.valueOf(19);
            r.capacity = 4;
            r.stock = 8;
            r.totalQuantity = 10;
            r.availableQuantity = 8;
            return resources.save(r);
        });
        if (resource.categoryRef == null) {
            resource.categoryRef = category;
            resource.category = category.name;
            resource = resources.save(resource);
        }
        ManagedResource guided = resources.findAll().stream().filter(r -> "Guided Service Session".equals(r.name)).findFirst().orElseGet(() -> {
            ManagedResource r = new ManagedResource();
            r.name = "Guided Service Session";
            r.category = "Service";
            r.description = "Service-style catalog seed";
            r.status = Enums.ResourceStatus.ACTIVE;
            r.totalQuantity = 6;
            r.availableQuantity = 5;
            return resources.save(r);
        });
        Banner banner = banners.findAll().stream().filter(b -> "Canonical Business Platform".equals(b.title)).findFirst().orElseGet(() -> {
            Banner b = new Banner();
            b.title = "Canonical Business Platform";
            b.imageUrl = "";
            b.linkUrl = "/resources";
            b.enabled = true;
            return banners.save(b);
        });
        Announcement announcement = announcements.findAll().stream().filter(a -> "Welcome to the Canonical Business Template".equals(a.title)).findFirst().orElseGet(() -> {
            Announcement a = new Announcement();
            a.title = "Welcome to the Canonical Business Template";
            a.content = "Reference announcement";
            a.published = true;
            return announcements.save(a);
        });

        Long resourceId = resource.id;
        Instant updatedAt = resource.updatedAt;
        BigDecimal displayPrice = resource.displayPrice;
        Integer capacity = resource.capacity;
        Integer stock = resource.stock;

        DemoMediaSeedReport first = demoMediaSeeder.seedFrom(Path.of("../config/demo-media.yaml"), Path.of(".."));
        Assertions.assertEquals(5, first.imported(), first.messages().toString());
        Assertions.assertEquals(0, first.unresolved(), first.messages().toString());
        long mediaCount = media.count();
        DemoMediaSeedReport second = demoMediaSeeder.seedFrom(Path.of("../config/demo-media.yaml"), Path.of(".."));
        Assertions.assertEquals(0, second.imported(), second.messages().toString());
        Assertions.assertEquals(mediaCount, media.count());

        ManagedResource after = resources.findById(resourceId).orElseThrow();
        Assertions.assertEquals("Shared Equipment Kit", after.name);
        Assertions.assertEquals("Equipment", after.category);
        Assertions.assertEquals(category.id, after.categoryRef.id);
        Assertions.assertEquals(Enums.ResourceStatus.ACTIVE, after.status);
        Assertions.assertEquals(0, displayPrice.compareTo(after.displayPrice));
        Assertions.assertEquals(capacity, after.capacity);
        Assertions.assertEquals(stock, after.stock);
        Assertions.assertEquals(10, after.totalQuantity);
        Assertions.assertEquals(8, after.availableQuantity);
        Assertions.assertEquals(updatedAt, after.updatedAt);

        List<MediaAsset> covers = media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("RESOURCE", resourceId, "COVER");
        Assertions.assertEquals(1, covers.size());
        Assertions.assertTrue(covers.getFirst().caption.contains("seed:demo-media:resource-shared-equipment-kit-cover"));
        Assertions.assertEquals(1, media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("RESOURCE", guided.id, "COVER").size());
        Assertions.assertEquals(1, media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("BANNER", banner.id, "IMAGE").size());
        Assertions.assertEquals(1, media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc("ANNOUNCEMENT", announcement.id, "COVER").size());

        mvc.perform(get("/api/resources").header("Authorization", "Bearer " + token).param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Shared Equipment Kit")));
        mvc.perform(get("/api/public/resources").param("size", "100"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("Shared Equipment Kit")));
        mvc.perform(get("/api/public/resources/" + resourceId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.name").value("Shared Equipment Kit"));
        mvc.perform(get("/api/public/media").param("ownerType", "RESOURCE").param("ownerId", resourceId.toString()).param("slotName", "COVER"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].publicUrl").value(org.hamcrest.Matchers.containsString("/uploads/")))
                .andExpect(jsonPath("$.data[0].originalName").value("shared-equipment-kit-cover.jpg"));
        mvc.perform(get(covers.getFirst().publicUrl.replace("http://localhost:8080", "")))
                .andExpect(status().isOk())
                .andExpect(header().string("Content-Type", org.hamcrest.Matchers.containsString("image/jpeg")));
    }

    @Test
    void canonicalAliasesExposeCatalogReservationAndTaskLanguage() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");

        mvc.perform(get("/api/catalog").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());

        mvc.perform(post("/api/reservations").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"resourceId":1,"startTime":"%s","endTime":"%s","amount":15.00,"notes":"canonical alias"}
                                """.formatted(Instant.now().plusSeconds(10800), Instant.now().plusSeconds(14400))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.status").value("PENDING"));

        mvc.perform(get("/api/reservations").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());

        Long userId = users.findByUsername("user").orElseThrow().id;
        mvc.perform(post("/api/tasks").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"type\":\"GENERAL\",\"title\":\"Canonical task\",\"assigneeId\":" + userId + ",\"priority\":\"NORMAL\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.status").value("PENDING"));

        mvc.perform(get("/api/tasks").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());
    }

    @Test
    void categoryCrudAndCatalogRelationWork() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(post("/api/categories").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Rooms\",\"description\":\"Room-like catalog grouping\",\"status\":\"ACTIVE\",\"sortOrder\":1}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.name").value("Rooms"));
        Long categoryId = categories.findByName("Rooms").orElseThrow().id;
        mvc.perform(post("/api/catalog").header("Authorization", "Bearer " + token).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Category linked item\",\"categoryId\":" + categoryId + ",\"summary\":\"Linked\",\"description\":\"Uses relation\",\"totalQuantity\":1,\"availableQuantity\":1}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.category").value("Rooms"));
        mvc.perform(get("/api/catalog").header("Authorization", "Bearer " + token).param("category", "Rooms"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.content").isArray());
    }

    @Test
    void reservationLifecycleCreatesHistoryAndRejectsInvalidTransitions() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");
        mvc.perform(post("/api/reservations").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"resourceId":1,"startTime":"%s","endTime":"%s","amount":10,"notes":"history"}
                                """.formatted(Instant.now().plusSeconds(20000), Instant.now().plusSeconds(24000))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.status").value("PENDING"));
        Long id = bookings.findAll().stream().map(b -> b.id).max(Long::compareTo).orElseThrow();
        mvc.perform(post("/api/reservations/" + id + "/complete").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"too early\"}"))
                .andExpect(status().isBadRequest());
        mvc.perform(post("/api/reservations/" + id + "/approve").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"ok\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("APPROVED"));
        mvc.perform(post("/api/reservations/" + id + "/activate").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"active\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("ACTIVE"));
        mvc.perform(post("/api/reservations/" + id + "/complete").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"done\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("COMPLETED"));
        Assertions.assertEquals(4, reservationHistory.findByBookingIdOrderByChangedAtAsc(id).size());
        Assertions.assertTrue(reservationHistory.findByBookingIdOrderByChangedAtAsc(id).stream().allMatch(h -> h.changedBy != null));
    }

    @Test
    void taskLifecycleHooksAndNotificationsWork() throws Exception {
        String adminToken = token("admin", "admin123");
        String userToken = token("user", "user123");
        Long userId = users.findByUsername("user").orElseThrow().id;
        mvc.perform(post("/api/tasks").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"type\":\"INSPECTION\",\"title\":\"Inspect item\",\"assigneeId\":" + userId + ",\"priority\":\"HIGH\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("PENDING"));
        Long taskId = tasks.findAll().stream().map(t -> t.id).max(Long::compareTo).orElseThrow();
        Assertions.assertTrue(notifications.countByUserIdAndReadFalse(userId) > 0);
        mvc.perform(post("/api/tasks/" + taskId + "/start").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("IN_PROGRESS"));
        mvc.perform(post("/api/tasks/" + taskId + "/notes").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"working\"}"))
                .andExpect(status().isOk());
        mvc.perform(post("/api/tasks/" + taskId + "/issue").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON).content("{\"note\":\"blocked\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("ISSUE_REPORTED"));
        mvc.perform(post("/api/tasks/" + taskId + "/complete").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("COMPLETED"));
    }

    @Test
    void reviewEligibilityModerationAndNotificationsWork() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");
        mvc.perform(post("/api/catalog").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Review target\",\"category\":\"Review\",\"summary\":\"Review target\",\"description\":\"Fresh target\",\"totalQuantity\":1,\"availableQuantity\":1}"))
                .andExpect(status().isOk());
        Long targetId = resources.findAll().stream().filter(r -> "Review target".equals(r.name)).map(r -> r.id).findFirst().orElseThrow();
        mvc.perform(post("/api/reviews").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"targetType\":\"RESOURCE\",\"targetId\":" + targetId + ",\"rating\":5,\"text\":\"Too early\"}"))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/reservations").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"resourceId":%d,"startTime":"%s","endTime":"%s","amount":10,"notes":"review"}
                                """.formatted(targetId, Instant.now().plusSeconds(30000), Instant.now().plusSeconds(34000))))
                .andExpect(status().isOk());
        Long bookingId = bookings.findAll().stream().map(b -> b.id).max(Long::compareTo).orElseThrow();
        mvc.perform(post("/api/reservations/" + bookingId + "/approve").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isOk());
        mvc.perform(post("/api/reservations/" + bookingId + "/activate").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isOk());
        mvc.perform(post("/api/reservations/" + bookingId + "/complete").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isOk());
        mvc.perform(post("/api/reviews").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"targetType\":\"RESOURCE\",\"targetId\":" + targetId + ",\"rating\":5,\"text\":\"Useful\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("PENDING"));
        Long reviewId = reviews.findAll().stream().map(r -> r.id).max(Long::compareTo).orElseThrow();
        mvc.perform(get("/api/reviews/eligible-targets").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].targetType").value("RESOURCE"));
        mvc.perform(put("/api/reviews/" + reviewId).header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"targetType\":\"RESOURCE\",\"targetId\":" + targetId + ",\"rating\":4,\"text\":\"Updated before publish\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.rating").value(4));
        mvc.perform(put("/api/reviews/" + reviewId).header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"targetType\":\"RESOURCE\",\"targetId\":" + targetId + ",\"rating\":3,\"text\":\"Wrong owner\"}"))
                .andExpect(status().isForbidden());
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "review.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + userToken).param("ownerType", "REVIEW").param("ownerId", reviewId.toString()).param("slotName", "ATTACHMENT"))
                .andExpect(status().isOk());
        mvc.perform(post("/api/reviews/" + reviewId + "/moderate").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"status\":\"VISIBLE\",\"note\":\"ok\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("VISIBLE"));
        mvc.perform(put("/api/reviews/" + reviewId).header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"targetType\":\"RESOURCE\",\"targetId\":" + targetId + ",\"rating\":2,\"text\":\"No edit after publish\"}"))
                .andExpect(status().isBadRequest());
        mvc.perform(get("/api/reviews/public").param("targetType", "RESOURCE").param("targetId", targetId.toString()))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.content[0].status").value("VISIBLE"));
        mvc.perform(get("/api/public/media").param("ownerType", "REVIEW").param("ownerId", reviewId.toString()))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data[0].ownerType").value("REVIEW"));
        mvc.perform(post("/api/reviews/" + reviewId + "/moderate").header("Authorization", "Bearer " + adminToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"status\":\"HIDDEN\",\"note\":\"hide\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.status").value("HIDDEN"));
        mvc.perform(get("/api/reviews/public").param("targetType", "RESOURCE").param("targetId", targetId.toString()))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.content").isEmpty());
        mvc.perform(get("/api/notifications").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.content").isArray());
        mvc.perform(post("/api/notifications/read-all").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk());
    }

    @Test
    void dashboardReturnsReusableArchetypePayload() throws Exception {
        String token = token("admin", "admin123");
        mvc.perform(get("/api/admin/dashboard").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.metrics.totalCatalogItems").exists())
                .andExpect(jsonPath("$.data.statusDistribution.tasks").exists())
                .andExpect(jsonPath("$.data.queues.reviews").isArray())
                .andExpect(jsonPath("$.data.personalWorkspace.myTasks").isArray())
                .andExpect(jsonPath("$.data.accountCenter.profile.username").value("admin"));
    }

    @Test
    void orderLifecycleSupportsFulfillCompleteAndRefund() throws Exception {
        String userToken = token("user", "user123");
        String adminToken = token("admin", "admin123");
        mvc.perform(post("/api/orders").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"items\":[{\"resourceId\":1,\"itemName\":\"Catalog item\",\"quantity\":1,\"unitPrice\":12.00}]}"))
                .andExpect(status().isOk());
        Long orderId = orders.findAll().stream().map(o -> o.id).max(Long::compareTo).orElseThrow();
        mvc.perform(post("/api/orders/" + orderId + "/pay-demo").header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.businessStatus").value("PAID"));
        mvc.perform(post("/api/orders/" + orderId + "/fulfill").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.businessStatus").value("FULFILLED"));
        mvc.perform(post("/api/orders/" + orderId + "/complete").header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.businessStatus").value("COMPLETED"));
    }

    @Test
    void moduleToggleConfigMapsDisabledModulesToPaths() {
        ModuleConfigService modules = new ModuleConfigService("forum,task,review,order");
        Assertions.assertFalse(modules.enabled("forum"));
        Assertions.assertFalse(modules.enabled("task"));
        Assertions.assertFalse(modules.enabled("review"));
        Assertions.assertFalse(modules.enabled("order"));
        Assertions.assertTrue(modules.enabled("catalog"));
        Assertions.assertTrue(modules.disabledForPath("/api/forum/posts"));
        Assertions.assertTrue(modules.disabledForPath("/api/tasks"));
        Assertions.assertTrue(modules.disabledForPath("/api/reviews/moderation"));
        Assertions.assertTrue(modules.disabledForPath("/api/orders"));
        Assertions.assertFalse(modules.disabledForPath("/api/catalog"));
    }

    @Test
    void ownAvatarAndOwnPostAttachmentAuthorizationWork() throws Exception {
        String userToken = token("user", "user123");
        String otherToken = token("other", "other123");
        Long userId = users.findByUsername("user").orElseThrow().id;
        Long adminId = users.findByUsername("admin").orElseThrow().id;
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "avatar.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + userToken).param("ownerType", "USER").param("ownerId", userId.toString()).param("slotName", "AVATAR"))
                .andExpect(status().isOk());
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "bad-avatar.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + userToken).param("ownerType", "USER").param("ownerId", adminId.toString()).param("slotName", "AVATAR"))
                .andExpect(status().isForbidden());

        mvc.perform(post("/api/forum/posts").header("Authorization", "Bearer " + otherToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Other post\",\"content\":\"Owned by another user\"}"))
                .andExpect(status().isOk());
        Long adminPostId = posts.findAll().stream().filter(p -> "Other post".equals(p.title)).map(p -> p.id).findFirst().orElseThrow();
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "bad-post.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + userToken).param("ownerType", "FORUM_POST").param("ownerId", adminPostId.toString()).param("slotName", "ATTACHMENT"))
                .andExpect(status().isForbidden());
        mvc.perform(post("/api/forum/posts").header("Authorization", "Bearer " + userToken).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"User post\",\"content\":\"Owned by user\"}"))
                .andExpect(status().isOk());
        Long userPostId = posts.findAll().stream().filter(p -> "User post".equals(p.title)).map(p -> p.id).findFirst().orElseThrow();
        mvc.perform(multipart("/api/media").file(new MockMultipartFile("file", "post.png", "image/png", new byte[] { 1 }))
                        .header("Authorization", "Bearer " + userToken).param("ownerType", "FORUM_POST").param("ownerId", userPostId.toString()).param("slotName", "ATTACHMENT"))
                .andExpect(status().isOk());
    }
}
