package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
class DashboardService {
    private final UserRepo users; private final ResourceRepo resources; private final BookingRepo bookings; private final OrderRepo orders;
    private final WalletTxRepo walletTx; private final ForumPostRepo posts; private final FeedbackRepo feedback; private final AnnouncementRepo announcements;
    private final CategoryRepo categories; private final TaskRepo tasks; private final ReviewRepo reviews; private final AuthFacade auth;
    private final ModuleConfigService modules; private final DashboardAnalyticsService analytics;
    DashboardService(UserRepo users, ResourceRepo resources, BookingRepo bookings, OrderRepo orders, WalletTxRepo walletTx, ForumPostRepo posts, FeedbackRepo feedback, AnnouncementRepo announcements, CategoryRepo categories, TaskRepo tasks, ReviewRepo reviews, AuthFacade auth, ModuleConfigService modules, DashboardAnalyticsService analytics) {
        this.users = users; this.resources = resources; this.bookings = bookings; this.orders = orders; this.walletTx = walletTx; this.posts = posts; this.feedback = feedback; this.announcements = announcements; this.categories = categories; this.tasks = tasks; this.reviews = reviews; this.auth = auth;
        this.modules = modules; this.analytics = analytics;
    }
    Map<String, Object> dashboard() {
        Map<String, Object> stats = new LinkedHashMap<>();
        Map<String, Object> metrics = new LinkedHashMap<>();
        metrics.put("totalUsers", users.count());
        if (modules.enabled("catalog")) metrics.put("totalCatalogItems", resources.count());
        if (modules.enabled("category")) metrics.put("totalCategories", categories.count());
        if (modules.enabled("reservation")) metrics.put("totalReservations", bookings.count());
        if (modules.enabled("order")) {
            metrics.put("totalOrders", orders.count());
            metrics.put("paidRevenue", orders.paidRevenue());
        }
        if (modules.enabled("task")) metrics.put("openTasks", tasks.countByStatus(Enums.TaskStatus.PENDING) + tasks.countByStatus(Enums.TaskStatus.IN_PROGRESS) + tasks.countByStatus(Enums.TaskStatus.ISSUE_REPORTED));
        if (modules.enabled("feedback")) metrics.put("openFeedback", feedback.countByStatus(Enums.FeedbackStatus.OPEN) + feedback.countByStatus(Enums.FeedbackStatus.IN_PROGRESS));
        if (modules.enabled("review")) metrics.put("visibleReviews", reviews.countByStatus(Enums.ReviewStatus.VISIBLE));
        if (modules.enabled("forum")) metrics.put("forumPosts", posts.count());
        stats.put("metrics", metrics);
        Map<String, Object> statusDistribution = new LinkedHashMap<>();
        if (modules.enabled("reservation")) statusDistribution.put("reservations", statusCounts(bookings.findAll().stream().map(b -> b.status.name()).toList()));
        if (modules.enabled("order")) statusDistribution.put("orders", statusCounts(orders.findAll().stream().map(o -> o.businessStatus.name()).toList()));
        if (modules.enabled("task")) statusDistribution.put("tasks", statusCounts(tasks.findAll().stream().map(t -> t.status.name()).toList()));
        if (modules.enabled("review")) statusDistribution.put("reviews", statusCounts(reviews.findAll().stream().map(r -> r.status.name()).toList()));
        stats.put("statusDistribution", statusDistribution);
        stats.put("analytics", analytics.executiveAnalytics());

        List<Map<String, Object>> recentActivity = new ArrayList<>();
        if (modules.enabled("content")) recentActivity.add(Map.of("label", "Recent announcements", "count", announcements.findAll(PageRequest.of(0, 5, Sort.by("createdAt").descending())).getNumberOfElements()));
        if (modules.enabled("reservation")) recentActivity.add(Map.of("label", "Latest reservations", "count", bookings.findAll(PageRequest.of(0, 5, Sort.by("createdAt").descending())).getNumberOfElements()));
        if (modules.enabled("task")) recentActivity.add(Map.of("label", "Latest tasks", "count", tasks.findAll(PageRequest.of(0, 5, Sort.by("updatedAt").descending())).getNumberOfElements()));
        stats.put("recentActivity", recentActivity);

        List<Map<String, Object>> alerts = new ArrayList<>();
        if (modules.enabled("reservation")) alerts.add(Map.of("label", "Pending reservations", "count", bookings.findAll().stream().filter(b -> b.status == Enums.BookingStatus.PENDING).count()));
        if (modules.enabled("review")) alerts.add(Map.of("label", "Pending reviews", "count", reviews.countByStatus(Enums.ReviewStatus.PENDING)));
        if (modules.enabled("task")) alerts.add(Map.of("label", "Issue tasks", "count", tasks.countByStatus(Enums.TaskStatus.ISSUE_REPORTED)));
        stats.put("alerts", alerts);

        List<String> quickActions = new ArrayList<>();
        if (modules.enabled("catalog")) quickActions.add("Create catalog item");
        if (modules.enabled("reservation")) quickActions.add("Review reservations");
        if (modules.enabled("review")) quickActions.add("Moderate reviews");
        if (modules.enabled("task")) quickActions.add("Inspect task queue");
        stats.put("quickActions", quickActions);

        Map<String, Object> queues = new LinkedHashMap<>();
        if (modules.enabled("reservation")) queues.put("reservations", bookings.findAll(PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        if (modules.enabled("task")) queues.put("tasks", tasks.findAll(PageRequest.of(0, 6, Sort.by("updatedAt").descending())).getContent());
        if (modules.enabled("review")) queues.put("reviews", reviews.findAll(PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        if (modules.enabled("feedback")) queues.put("feedback", feedback.findAll(PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        stats.put("queues", queues);

        Long currentUserId = Current.user().id;
        Map<String, Object> personalWorkspace = new LinkedHashMap<>();
        if (modules.enabled("task")) personalWorkspace.put("myTasks", tasks.findByAssigneeId(currentUserId, PageRequest.of(0, 6, Sort.by("updatedAt").descending())).getContent());
        if (modules.enabled("reservation")) personalWorkspace.put("myReservations", bookings.findByUserId(currentUserId, PageRequest.of(0, 6, Sort.by("startTime").descending())).getContent());
        if (modules.enabled("order")) personalWorkspace.put("myOrders", orders.findByUserId(currentUserId, PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        stats.put("personalWorkspace", personalWorkspace);

        Map<String, Object> accountCenter = new LinkedHashMap<>();
        accountCenter.put("profile", UserView.of(auth.current()));
        if (modules.enabled("review")) accountCenter.put("reviews", reviews.findByOwnerId(currentUserId, PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        if (modules.enabled("walletDemo")) accountCenter.put("walletTransactions", walletTx.findByWalletUserId(currentUserId, PageRequest.of(0, 6, Sort.by("createdAt").descending())).getContent());
        stats.put("accountCenter", accountCenter);
        return stats;
    }
    private Map<String, Long> statusCounts(List<String> statuses) {
        Map<String, Long> counts = new LinkedHashMap<>();
        statuses.forEach(s -> counts.merge(s, 1L, Long::sum));
        return counts;
    }
}
