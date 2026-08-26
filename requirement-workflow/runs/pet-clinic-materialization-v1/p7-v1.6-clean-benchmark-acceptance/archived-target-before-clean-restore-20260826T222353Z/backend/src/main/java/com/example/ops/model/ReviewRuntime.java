package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.IOException;
import java.util.*;

interface ReviewEligibilityPolicy { boolean canReview(User user, String targetType, Long targetId); }

@Service
class DefaultReviewEligibilityPolicy implements ReviewEligibilityPolicy {
    private final BookingRepo bookings; private final OrderRepo orders;
    DefaultReviewEligibilityPolicy(BookingRepo bookings, OrderRepo orders) { this.bookings = bookings; this.orders = orders; }
    public boolean canReview(User user, String targetType, Long targetId) {
        if ("ORDER".equalsIgnoreCase(targetType)) return orders.findById(targetId).filter(o -> Objects.equals(o.user.id, user.id) && o.businessStatus == Enums.BusinessStatus.COMPLETED).isPresent();
        if ("CATALOG".equalsIgnoreCase(targetType) || "RESOURCE".equalsIgnoreCase(targetType)) {
            return bookings.findByUserId(user.id, PageRequest.of(0, 100)).stream().anyMatch(b -> Objects.equals(b.resource.id, targetId) && b.status == Enums.BookingStatus.COMPLETED);
        }
        return false;
    }
}

@Service
class ReviewService {
    private final ReviewRepo reviews; private final UserRepo users; private final BookingRepo bookings; private final OrderRepo orders; private final UploadService upload; private final ReviewEligibilityPolicy eligibility;
    ReviewService(ReviewRepo reviews, UserRepo users, BookingRepo bookings, OrderRepo orders, UploadService upload, ReviewEligibilityPolicy eligibility) { this.reviews = reviews; this.users = users; this.bookings = bookings; this.orders = orders; this.upload = upload; this.eligibility = eligibility; }
    Page<Review> own(Pageable pageable) { return reviews.findByOwnerId(Current.user().id, pageable); }
    Page<Review> publicFor(String targetType, Long targetId, Pageable pageable) { return reviews.findByTargetTypeAndTargetIdAndStatus(targetType.toUpperCase(Locale.ROOT), targetId, Enums.ReviewStatus.VISIBLE, pageable); }
    Page<Review> moderation(Enums.ReviewStatus status, Pageable pageable) { return status == null ? reviews.findAll(pageable) : reviews.findByStatus(status, pageable); }
    List<ReviewTargetOption> eligibleTargets() {
        Long userId = Current.user().id;
        List<ReviewTargetOption> options = new ArrayList<>();
        bookings.findByUserId(userId, PageRequest.of(0, 200, Sort.by("createdAt").descending())).stream()
                .filter(b -> b.status == Enums.BookingStatus.COMPLETED)
                .forEach(b -> options.add(new ReviewTargetOption("RESOURCE", b.resource.id, b.resource.name, "Completed reservation #" + b.id)));
        orders.findByUserId(userId, PageRequest.of(0, 200, Sort.by("createdAt").descending())).stream()
                .filter(o -> o.businessStatus == Enums.BusinessStatus.COMPLETED)
                .forEach(o -> options.add(new ReviewTargetOption("ORDER", o.id, o.orderNumber, "Completed order")));
        return options.stream()
                .collect(java.util.stream.Collectors.toMap(o -> o.targetType() + ":" + o.targetId(), o -> o, (a, b) -> a, LinkedHashMap::new))
                .values().stream().toList();
    }
    @Transactional Review create(ReviewRequest req) {
        String targetType = Optional.ofNullable(RequestParams.blankToNull(req.targetType())).orElseThrow(() -> new IllegalArgumentException("Review target is required")).toUpperCase(Locale.ROOT);
        if (req.targetId() == null) throw new IllegalArgumentException("Review target is required");
        if (req.rating() == null || req.rating() < 1 || req.rating() > 5) throw new IllegalArgumentException("Rating must be 1-5");
        if (req.text() == null || req.text().isBlank()) throw new IllegalArgumentException("Review text is required");
        User u = users.findById(Current.user().id).orElseThrow();
        if (!eligibility.canReview(u, targetType, req.targetId())) throw new AccessDeniedException("Review eligibility not satisfied");
        Review r = new Review(); r.owner = u; r.targetType = targetType; r.targetId = req.targetId(); r.rating = req.rating(); r.text = req.text().trim(); return reviews.save(r);
    }
    @Transactional Review updateOwn(Long id, ReviewRequest req) {
        Review r = reviews.findById(id).orElseThrow();
        if (!Objects.equals(r.owner.id, Current.user().id)) throw new AccessDeniedException("Not your review");
        if (r.status == Enums.ReviewStatus.VISIBLE) throw new IllegalArgumentException("Published reviews require moderation changes");
        if (req.rating() == null || req.rating() < 1 || req.rating() > 5) throw new IllegalArgumentException("Rating must be 1-5");
        if (req.text() == null || req.text().isBlank()) throw new IllegalArgumentException("Review text is required");
        r.rating = req.rating(); r.text = req.text(); return r;
    }
    @Transactional void deleteOwn(Long id) throws IOException {
        Review r = reviews.findById(id).orElseThrow();
        if (!Objects.equals(r.owner.id, Current.user().id)) throw new AccessDeniedException("Not your review");
        upload.deleteForOwner("REVIEW", id);
        reviews.delete(r);
    }
    @Transactional Review moderate(Long id, ReviewModerationRequest req) {
        Review r = reviews.findById(id).orElseThrow();
        if (!Set.of(Enums.ReviewStatus.VISIBLE, Enums.ReviewStatus.HIDDEN, Enums.ReviewStatus.REJECTED).contains(req.status())) throw new IllegalArgumentException("Invalid moderation status");
        r.status = req.status(); return r;
    }
}
