package com.example.ops.model;

import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.sql.Date;
import java.sql.Timestamp;
import java.time.*;
import java.util.*;
import java.util.stream.Collectors;

record DashboardAnalyticsView(
        List<DashboardChartView> charts,
        int rangeDays,
        Instant generatedAt,
        boolean empty
) {}

record DashboardChartView(
        String key,
        String sectionType,
        String visualType,
        String metric,
        String source,
        String titleKey,
        String descriptionKey,
        String xLabelKey,
        String yLabelKey,
        List<String> labels,
        List<DashboardChartSeries> series,
        List<DashboardChartPoint> data,
        boolean empty
) {}

record DashboardChartSeries(String key, String nameKey, String name, List<BigDecimal> values) {}

record DashboardChartPoint(String key, String labelKey, String label, BigDecimal value) {}

@Service
class DashboardAnalyticsService {
    private static final int RANGE_DAYS = 7;
    private final ResourceRepo resources;
    private final BookingRepo bookings;
    private final OrderRepo orders;
    private final TaskRepo tasks;
    private final ReviewRepo reviews;
    private final ModuleConfigService modules;

    DashboardAnalyticsService(ResourceRepo resources, BookingRepo bookings, OrderRepo orders, TaskRepo tasks, ReviewRepo reviews, ModuleConfigService modules) {
        this.resources = resources;
        this.bookings = bookings;
        this.orders = orders;
        this.tasks = tasks;
        this.reviews = reviews;
        this.modules = modules;
    }

    DashboardAnalyticsView executiveAnalytics() {
        List<DashboardChartView> charts = new ArrayList<>();
        trendChart().ifPresent(charts::add);
        if (modules.enabled("catalog") && resources.count() > 0) {
            charts.add(categoryComparisonChart());
            charts.add(catalogStatusDistributionChart());
        } else {
            statusDistributionFallback().ifPresent(charts::add);
        }
        List<DashboardChartView> nonEmpty = charts.stream().filter(chart -> !chart.empty()).toList();
        return new DashboardAnalyticsView(nonEmpty, RANGE_DAYS, Instant.now(), nonEmpty.isEmpty());
    }

    private Optional<DashboardChartView> trendChart() {
        Instant start = startInstant();
        if (modules.enabled("order") && orders.count() > 0) {
            List<Object[]> rows = orders.summarizeCreatedByDay(start);
            Map<LocalDate, BigDecimal> values = rows.stream().collect(Collectors.toMap(
                    row -> toDate(row[0]),
                    row -> toBigDecimal(row[2]),
                    BigDecimal::add,
                    LinkedHashMap::new
            ));
            return Optional.of(trend("ordersAmountTrend", "AMOUNT_OVER_TIME", "ORDER", "dashboard.analytics.ordersAmountTrend",
                    "dashboard.analytics.ordersAmountTrendDescription", "dashboard.analytics.seriesAmount", "dashboard.analytics.amountAxis", values));
        }
        if (modules.enabled("reservation") && bookings.count() > 0) {
            return Optional.of(trend("reservationsCountTrend", "COUNT_OVER_TIME", "RESERVATION", "dashboard.analytics.reservationsTrend",
                    "dashboard.analytics.reservationsTrendDescription", "dashboard.analytics.seriesReservations", "dashboard.analytics.countAxis",
                    countByDate(bookings.countCreatedByDay(start))));
        }
        if (modules.enabled("task") && tasks.count() > 0) {
            return Optional.of(trend("tasksCountTrend", "COUNT_OVER_TIME", "TASK", "dashboard.analytics.tasksTrend",
                    "dashboard.analytics.tasksTrendDescription", "dashboard.analytics.seriesTasks", "dashboard.analytics.countAxis",
                    countByDate(tasks.countCreatedByDay(start))));
        }
        return Optional.empty();
    }

    private DashboardChartView categoryComparisonChart() {
        return comparison("catalogCategoryComparison", "CATEGORY_COMPARISON", "CATALOG", "dashboard.analytics.catalogCategoryComparison",
                "dashboard.analytics.catalogCategoryComparisonDescription", "dashboard.analytics.categoryAxis", "dashboard.analytics.countAxis",
                resources.countByCategoryGrouped().stream().limit(8).toList(), "dashboard.analytics.seriesCatalogItems");
    }

    private DashboardChartView catalogStatusDistributionChart() {
        return distribution("catalogStatusDistribution", "STATUS_DISTRIBUTION", "CATALOG", "dashboard.analytics.catalogStatusDistribution",
                "dashboard.analytics.catalogStatusDistributionDescription", resources.countByStatusGrouped());
    }

    private Optional<DashboardChartView> statusDistributionFallback() {
        if (modules.enabled("order") && orders.count() > 0) {
            return Optional.of(distribution("ordersStatusDistribution", "STATUS_DISTRIBUTION", "ORDER", "dashboard.analytics.ordersStatusDistribution",
                    "dashboard.analytics.ordersStatusDistributionDescription", orders.countByBusinessStatusGrouped()));
        }
        if (modules.enabled("reservation") && bookings.count() > 0) {
            return Optional.of(distribution("reservationsStatusDistribution", "STATUS_DISTRIBUTION", "RESERVATION", "dashboard.analytics.reservationsStatusDistribution",
                    "dashboard.analytics.reservationsStatusDistributionDescription", bookings.countByStatusGrouped()));
        }
        if (modules.enabled("task") && tasks.count() > 0) {
            return Optional.of(distribution("tasksStatusDistribution", "STATUS_DISTRIBUTION", "TASK", "dashboard.analytics.tasksStatusDistribution",
                    "dashboard.analytics.tasksStatusDistributionDescription", tasks.countByStatusGrouped()));
        }
        if (modules.enabled("review") && reviews.count() > 0) {
            return Optional.of(distribution("reviewsStatusDistribution", "STATUS_DISTRIBUTION", "REVIEW", "dashboard.analytics.reviewsStatusDistribution",
                    "dashboard.analytics.reviewsStatusDistributionDescription", reviews.countByStatusGrouped()));
        }
        return Optional.empty();
    }

    private DashboardChartView trend(String key, String metric, String source, String titleKey, String descriptionKey, String seriesKey, String yLabelKey, Map<LocalDate, BigDecimal> values) {
        List<LocalDate> days = days();
        List<String> labels = days.stream().map(LocalDate::toString).toList();
        List<BigDecimal> seriesValues = days.stream().map(day -> values.getOrDefault(day, BigDecimal.ZERO)).toList();
        return new DashboardChartView(key, "TREND_CHART", "LINE", metric, source, titleKey, descriptionKey,
                "dashboard.analytics.dateAxis", yLabelKey, labels,
                List.of(new DashboardChartSeries(key + "Series", seriesKey, null, seriesValues)),
                List.of(), seriesValues.stream().allMatch(value -> value.compareTo(BigDecimal.ZERO) == 0));
    }

    private DashboardChartView comparison(String key, String metric, String source, String titleKey, String descriptionKey, String xLabelKey, String yLabelKey, List<Object[]> rows, String seriesKey) {
        List<DashboardChartPoint> points = points(rows, false);
        return new DashboardChartView(key, "COMPARISON_CHART", "BAR", metric, source, titleKey, descriptionKey, xLabelKey, yLabelKey,
                points.stream().map(DashboardChartPoint::label).toList(),
                List.of(new DashboardChartSeries(key + "Series", seriesKey, null, points.stream().map(DashboardChartPoint::value).toList())),
                points, points.isEmpty());
    }

    private DashboardChartView distribution(String key, String metric, String source, String titleKey, String descriptionKey, List<Object[]> rows) {
        List<DashboardChartPoint> points = points(rows, true);
        return new DashboardChartView(key, "DISTRIBUTION_CHART", "DOUGHNUT", metric, source, titleKey, descriptionKey,
                "dashboard.analytics.statusAxis", "dashboard.analytics.countAxis", points.stream().map(DashboardChartPoint::label).toList(),
                List.of(new DashboardChartSeries(key + "Series", "dashboard.analytics.seriesCount", null, points.stream().map(DashboardChartPoint::value).toList())),
                points, points.isEmpty());
    }

    private Map<LocalDate, BigDecimal> countByDate(List<Object[]> rows) {
        return rows.stream().collect(Collectors.toMap(
                row -> toDate(row[0]),
                row -> BigDecimal.valueOf(toLong(row[1])),
                BigDecimal::add,
                LinkedHashMap::new
        ));
    }

    private List<DashboardChartPoint> points(List<Object[]> rows, boolean statusLabels) {
        return rows.stream()
                .filter(row -> row.length > 1 && row[0] != null)
                .map(row -> {
                    String key = String.valueOf(row[0]);
                    String labelKey = statusLabels ? "status." + key : null;
                    return new DashboardChartPoint(key, labelKey, key, BigDecimal.valueOf(toLong(row[1])));
                })
                .toList();
    }

    private List<LocalDate> days() {
        LocalDate end = LocalDate.now(ZoneOffset.UTC);
        LocalDate start = end.minusDays(RANGE_DAYS - 1L);
        List<LocalDate> days = new ArrayList<>();
        for (int i = 0; i < RANGE_DAYS; i++) days.add(start.plusDays(i));
        return days;
    }

    private Instant startInstant() {
        return days().get(0).atStartOfDay().toInstant(ZoneOffset.UTC);
    }

    private LocalDate toDate(Object raw) {
        if (raw instanceof LocalDate value) return value;
        if (raw instanceof Date value) return value.toLocalDate();
        if (raw instanceof Timestamp value) return value.toInstant().atZone(ZoneOffset.UTC).toLocalDate();
        if (raw instanceof java.util.Date value) return value.toInstant().atZone(ZoneOffset.UTC).toLocalDate();
        if (raw instanceof Instant value) return value.atZone(ZoneOffset.UTC).toLocalDate();
        if (raw instanceof LocalDateTime value) return value.toLocalDate();
        String text = String.valueOf(raw);
        return LocalDate.parse(text.length() > 10 ? text.substring(0, 10) : text);
    }

    private long toLong(Object raw) {
        return raw instanceof Number value ? value.longValue() : Long.parseLong(String.valueOf(raw));
    }

    private BigDecimal toBigDecimal(Object raw) {
        if (raw instanceof BigDecimal value) return value;
        if (raw instanceof Number value) return BigDecimal.valueOf(value.doubleValue());
        return new BigDecimal(String.valueOf(raw));
    }
}
