package com.example.ops.model;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.*;
import org.springframework.security.config.annotation.authentication.builders.AuthenticationManagerBuilder;
import org.springframework.security.core.Authentication;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.*;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.math.BigDecimal;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

record LoginRequest(String username, String password) {}
record RegisterRequest(String username, String email, String password, String displayName) {}
record LoginResponse(String token, UserView user) {}
record UserView(Long id, String username, String email, String displayName, boolean enabled, Set<String> roles, Set<String> permissions) {
    static UserView of(User u) {
        Set<String> roles = new LinkedHashSet<>(); Set<String> perms = new LinkedHashSet<>();
        u.roles.forEach(r -> { roles.add(r.code); r.permissions.forEach(p -> perms.add(p.code)); });
        return new UserView(u.id, u.username, u.email, u.displayName, u.enabled, roles, perms);
    }
}
record UserUpdateRequest(String email, String displayName, String phone, Boolean enabled, Set<String> roles) {}
record ChangePasswordRequest(String oldPassword, String newPassword) {}
record CategoryRequest(String name, String description, Enums.CategoryStatus status, Integer sortOrder, Long parentCategoryId) {}
record ResourceRequest(String name, String category, Long categoryId, String summary, String description, String imageUrl, Enums.ResourceStatus status, BigDecimal displayPrice, Integer capacity, Integer stock, Integer totalQuantity, Integer availableQuantity) {}
record BookingRequest(Long resourceId, Instant startTime, Instant endTime, BigDecimal amount, String notes) {}
record DecisionRequest(String note) {}
record OrderItemRequest(Long resourceId, String itemName, int quantity, BigDecimal unitPrice) {}
record OrderRequest(List<OrderItemRequest> items) {}
record TaskRequest(String type, String title, String description, Long assigneeId, String relatedEntityType, Long relatedEntityId, Enums.TaskPriority priority, Instant scheduledAt, Instant dueAt, String note) {}
record TaskAssignRequest(Long assigneeId, String note) {}
record TaskNoteRequest(String note) {}
record ReviewRequest(String targetType, Long targetId, Integer rating, String text) {}
record ReviewModerationRequest(Enums.ReviewStatus status, String note) {}
record ReviewTargetOption(String targetType, Long targetId, String label, String detail) {}
record NotificationRequest(Long userId, String type, String title, String message, String relatedEntityType, Long relatedEntityId) {}
record RentalRequest(Long resourceId, Instant rentalStart, Instant expectedEnd, BigDecimal rentalPrice, BigDecimal deposit) {}
record WalletMutationRequest(BigDecimal amount, String note) {}
record ForumPostRequest(String title, String content, String imageUrl) {}
record CommentRequest(String content, Long parentId) {}
record FeedbackRequest(String subject, String message, String imageUrl) {}
record FeedbackReplyRequest(Enums.FeedbackStatus status, String reply) {}
record AnnouncementRequest(String title, String content, boolean published) {}
record BannerRequest(String title, String imageUrl, String linkUrl, int sortOrder, boolean enabled) {}
record MediaAssetUpdateRequest(String altText, String caption, Integer sortOrder, String ownerType, Long ownerId, String slotName, Boolean cover) {}


@Service
class OperationsService {
    final UserRepo users; final ResourceRepo resources; final BookingRepo bookings; final OrderRepo orders; final RentalRepo rentals;
    final WalletRepo wallets; final WalletTxRepo walletTx; final ForumPostRepo posts; final ForumCommentRepo comments; final ForumLikeRepo likes;
    final FeedbackRepo feedback; final AnnouncementRepo announcements; final BannerRepo banners; final UploadService upload; final CategoryRepo categories; final ReservationStatusHistoryRepo reservationHistory; final NotificationService notifications; final TaskRepo tasks; final ReviewRepo reviews;
    OperationsService(UserRepo users, ResourceRepo resources, BookingRepo bookings, OrderRepo orders, RentalRepo rentals, WalletRepo wallets, WalletTxRepo walletTx, ForumPostRepo posts, ForumCommentRepo comments, ForumLikeRepo likes, FeedbackRepo feedback, AnnouncementRepo announcements, BannerRepo banners, UploadService upload, CategoryRepo categories, ReservationStatusHistoryRepo reservationHistory, NotificationService notifications, TaskRepo tasks, ReviewRepo reviews) {
        this.users = users; this.resources = resources; this.bookings = bookings; this.orders = orders; this.rentals = rentals; this.wallets = wallets; this.walletTx = walletTx; this.posts = posts; this.comments = comments; this.likes = likes; this.feedback = feedback; this.announcements = announcements; this.banners = banners;
        this.upload = upload; this.categories = categories; this.reservationHistory = reservationHistory; this.notifications = notifications;
        this.tasks = tasks; this.reviews = reviews;
    }
    User me() { return users.findById(Current.user().id).orElseThrow(); }
    ManagedResource saveResource(Long id, ResourceRequest r) {
        ManagedResource e = id == null ? new ManagedResource() : resources.findById(id).orElseThrow();
        e.name = r.name();
        if (r.categoryId() != null) e.categoryRef = categories.findById(r.categoryId()).orElseThrow();
        else if (id == null) e.categoryRef = null;
        e.category = e.categoryRef != null ? e.categoryRef.name : Optional.ofNullable(r.category()).orElse("General");
        e.summary = r.summary();
        e.description = r.description(); e.imageUrl = null;
        if (r.status() != null) e.status = r.status();
        e.displayPrice = r.displayPrice();
        e.capacity = r.capacity();
        e.stock = r.stock();
        e.totalQuantity = Optional.ofNullable(r.totalQuantity()).orElse(0); e.availableQuantity = Optional.ofNullable(r.availableQuantity()).orElse(e.totalQuantity);
        return resources.save(e);
    }
    @Transactional void deleteResource(Long id) throws IOException {
        resources.deleteById(id);
        upload.deleteForOwner("RESOURCE", id);
    }
    @Transactional Booking createBooking(BookingRequest r) {
        if (!r.endTime().isAfter(r.startTime())) throw new IllegalArgumentException("End time must be after start time");
        if (bookings.existsByResourceIdAndStatusInAndStartTimeLessThanAndEndTimeGreaterThan(r.resourceId(), List.of(Enums.BookingStatus.PENDING, Enums.BookingStatus.APPROVED), r.endTime(), r.startTime())) {
            throw new IllegalArgumentException("Resource is already booked during this time");
        }
        Booking b = new Booking(); b.user = me(); b.resource = resources.findById(r.resourceId()).orElseThrow(); b.startTime = r.startTime(); b.endTime = r.endTime(); b.amount = Optional.ofNullable(r.amount()).orElse(BigDecimal.ZERO); b.notes = r.notes();
        Booking saved = bookings.save(b);
        recordReservationHistory(saved, null, saved.status, "Created");
        notifications.create(saved.user.id, "RESERVATION", "Reservation created", saved.resource.name, "RESERVATION", saved.id);
        return saved;
    }
    @Transactional Booking decideBooking(Long id, boolean approve, DecisionRequest req) {
        Booking b = bookings.findById(id).orElseThrow();
        if (b.status != Enums.BookingStatus.PENDING) throw new IllegalArgumentException("Only pending bookings can be approved or rejected");
        Enums.BookingStatus from = b.status;
        b.status = approve ? Enums.BookingStatus.APPROVED : Enums.BookingStatus.REJECTED; b.decisionNote = req.note();
        recordReservationHistory(b, from, b.status, req.note());
        notifications.create(b.user.id, "RESERVATION", approve ? "Reservation approved" : "Reservation rejected", b.resource.name, "RESERVATION", b.id);
        return b;
    }
    @Transactional Booking activateBooking(Long id, DecisionRequest req) { return transitionBooking(id, Enums.BookingStatus.APPROVED, Enums.BookingStatus.ACTIVE, req); }
    @Transactional Booking completeBooking(Long id, DecisionRequest req) { return transitionBooking(id, Enums.BookingStatus.ACTIVE, Enums.BookingStatus.COMPLETED, req); }
    @Transactional Booking cancelBooking(Long id) {
        Booking b = bookings.findById(id).orElseThrow();
        if (!Objects.equals(b.user.id, Current.user().id) && Current.user().permissions.stream().noneMatch("BOOKING_APPROVE"::equals)) throw new AccessDeniedException("Not your booking");
        if (b.status == Enums.BookingStatus.COMPLETED || b.status == Enums.BookingStatus.CANCELLED || b.status == Enums.BookingStatus.REJECTED) throw new IllegalArgumentException("Booking cannot be cancelled from " + b.status);
        Enums.BookingStatus from = b.status;
        b.status = Enums.BookingStatus.CANCELLED; recordReservationHistory(b, from, b.status, "Cancelled"); return b;
    }
    private Booking transitionBooking(Long id, Enums.BookingStatus expected, Enums.BookingStatus next, DecisionRequest req) {
        Booking b = bookings.findById(id).orElseThrow();
        if (b.status != expected) throw new IllegalArgumentException("Reservation cannot transition from " + b.status + " to " + next);
        Enums.BookingStatus from = b.status; b.status = next; recordReservationHistory(b, from, next, req == null ? null : req.note());
        notifications.create(b.user.id, "RESERVATION", "Reservation " + next.name().toLowerCase(Locale.ROOT).replace('_', ' '), b.resource.name, "RESERVATION", b.id);
        return b;
    }
    private void recordReservationHistory(Booking b, Enums.BookingStatus from, Enums.BookingStatus to, String note) {
        ReservationStatusHistory h = new ReservationStatusHistory(); h.booking = b; h.fromStatus = from; h.toStatus = to; h.changedBy = me(); h.note = note; reservationHistory.save(h);
    }
    @Transactional CustomerOrder createOrder(OrderRequest req) {
        CustomerOrder o = new CustomerOrder(); o.user = me(); o.orderNumber = "ORD-" + System.currentTimeMillis();
        for (OrderItemRequest i : req.items()) {
            OrderItem item = new OrderItem(); item.order = o; item.resourceId = i.resourceId(); item.itemName = i.itemName(); item.quantity = i.quantity(); item.unitPrice = i.unitPrice();
            o.items.add(item); o.totalAmount = o.totalAmount.add(i.unitPrice().multiply(BigDecimal.valueOf(i.quantity())));
        }
        return orders.save(o);
    }
    @Transactional CustomerOrder markOrderPaid(Long id) {
        CustomerOrder o = orders.findById(id).orElseThrow();
        if (!Objects.equals(o.user.id, Current.user().id) && Current.user().permissions.stream().noneMatch("ORDER_MANAGE"::equals)) throw new AccessDeniedException("Not your order");
        if (o.paymentStatus != Enums.PaymentStatus.UNPAID) throw new IllegalArgumentException("Only unpaid orders can be paid");
        o.paymentStatus = Enums.PaymentStatus.PAID; o.businessStatus = Enums.BusinessStatus.PAID; return o;
    }
    @Transactional CustomerOrder fulfillOrder(Long id) {
        CustomerOrder o = orders.findById(id).orElseThrow();
        if (o.businessStatus != Enums.BusinessStatus.PAID && o.businessStatus != Enums.BusinessStatus.PROCESSING) throw new IllegalArgumentException("Only paid orders can be fulfilled");
        o.businessStatus = Enums.BusinessStatus.FULFILLED; return o;
    }
    @Transactional CustomerOrder completeOrder(Long id) {
        CustomerOrder o = orders.findById(id).orElseThrow();
        if (o.businessStatus != Enums.BusinessStatus.FULFILLED) throw new IllegalArgumentException("Only fulfilled orders can be completed");
        o.businessStatus = Enums.BusinessStatus.COMPLETED; return o;
    }
    @Transactional CustomerOrder cancelOrder(Long id) {
        CustomerOrder o = orders.findById(id).orElseThrow();
        if (Set.of(Enums.BusinessStatus.COMPLETED, Enums.BusinessStatus.CANCELLED, Enums.BusinessStatus.REFUNDED).contains(o.businessStatus)) throw new IllegalArgumentException("Order is closed");
        o.businessStatus = Enums.BusinessStatus.CANCELLED; return o;
    }
    @Transactional CustomerOrder refundOrder(Long id) {
        CustomerOrder o = orders.findById(id).orElseThrow();
        if (o.paymentStatus != Enums.PaymentStatus.PAID) throw new IllegalArgumentException("Only paid orders can be refunded");
        o.paymentStatus = Enums.PaymentStatus.REFUNDED; o.businessStatus = Enums.BusinessStatus.REFUNDED; return o;
    }
    @Transactional Rental createRental(RentalRequest req) { Rental r = new Rental(); r.user = me(); r.resource = resources.findById(req.resourceId()).orElseThrow(); r.rentalStart = req.rentalStart(); r.expectedEnd = req.expectedEnd(); r.rentalPrice = req.rentalPrice(); r.deposit = req.deposit(); return rentals.save(r); }
    @Transactional Rental transitionRental(Long id, Enums.RentalStatus status) {
        Rental r = rentals.findById(id).orElseThrow();
        if (!validRentalTransition(r.status, status)) throw new IllegalArgumentException("Invalid rental transition from " + r.status + " to " + status);
        r.status = status; if (status == Enums.RentalStatus.RETURNED || status == Enums.RentalStatus.COMPLETED) r.actualReturnTime = Instant.now(); return r;
    }
    private boolean validRentalTransition(Enums.RentalStatus from, Enums.RentalStatus to) {
        return switch (from) {
            case CREATED -> Set.of(Enums.RentalStatus.PAID, Enums.RentalStatus.ACTIVE, Enums.RentalStatus.CANCELLED).contains(to);
            case PAID -> Set.of(Enums.RentalStatus.ACTIVE, Enums.RentalStatus.CANCELLED).contains(to);
            case ACTIVE -> Set.of(Enums.RentalStatus.RETURNED, Enums.RentalStatus.OVERDUE, Enums.RentalStatus.COMPLETED).contains(to);
            case OVERDUE -> Set.of(Enums.RentalStatus.RETURNED, Enums.RentalStatus.COMPLETED).contains(to);
            case RETURNED -> to == Enums.RentalStatus.COMPLETED;
            case COMPLETED, CANCELLED -> false;
        };
    }
    @Transactional WalletTransaction mutateWallet(Enums.WalletTxType type, WalletMutationRequest req) {
        Wallet w = wallets.findByUserId(Current.user().id).orElseGet(() -> { Wallet nw = new Wallet(); nw.user = me(); return wallets.save(nw); });
        BigDecimal amount = req.amount();
        if (amount == null || amount.compareTo(BigDecimal.ZERO) <= 0) throw new IllegalArgumentException("Amount must be positive");
        if (type == Enums.WalletTxType.DEBIT) amount = amount.negate();
        if (w.balance.add(amount).compareTo(BigDecimal.ZERO) < 0) throw new IllegalArgumentException("Insufficient balance");
        w.balance = w.balance.add(amount);
        WalletTransaction tx = new WalletTransaction(); tx.wallet = w; tx.type = type; tx.amount = req.amount(); tx.note = req.note(); return walletTx.save(tx);
    }
    @Transactional ForumPost createForumPost(ForumPostRequest req) {
        ForumPost p = new ForumPost(); p.author = me(); p.title = req.title(); p.content = req.content(); p.imageUrl = null; return posts.save(p);
    }
    @Transactional void deleteForumPost(Long id) throws IOException {
        ForumPost p = posts.findById(id).orElseThrow(); p.deleted = true; posts.save(p); upload.deleteForOwner("FORUM_POST", id);
    }
    @Transactional Feedback createFeedback(FeedbackRequest req) {
        Feedback f = new Feedback(); f.user = me(); f.subject = req.subject(); f.message = req.message(); f.imageUrl = null; return feedback.save(f);
    }
    @Transactional Announcement saveAnnouncement(Long id, AnnouncementRequest req) {
        Announcement a = id == null ? new Announcement() : announcements.findById(id).orElseThrow();
        a.title = req.title(); a.content = req.content(); a.published = req.published(); return announcements.save(a);
    }
    @Transactional void deleteAnnouncement(Long id) throws IOException {
        announcements.deleteById(id);
        upload.deleteForOwner("ANNOUNCEMENT", id);
    }
    @Transactional Banner saveBanner(Long id, BannerRequest req) {
        Banner b = id == null ? new Banner() : banners.findById(id).orElseThrow();
        b.title = req.title(); b.imageUrl = ""; b.linkUrl = req.linkUrl(); b.sortOrder = req.sortOrder(); b.enabled = req.enabled(); return banners.save(b);
    }
    @Transactional void deleteBanner(Long id) throws IOException {
        banners.deleteById(id);
        upload.deleteForOwner("BANNER", id);
    }
}
