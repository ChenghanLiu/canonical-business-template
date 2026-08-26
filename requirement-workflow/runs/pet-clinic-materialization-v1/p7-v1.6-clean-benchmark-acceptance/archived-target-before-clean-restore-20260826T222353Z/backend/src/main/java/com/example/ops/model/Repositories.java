package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.*;

interface UserRepo extends JpaRepository<User, Long> {
    Optional<User> findByUsername(String username);
    Optional<User> findByEmail(String email);
    boolean existsByUsername(String username);
    boolean existsByEmail(String email);
    @Query("select u from User u where lower(u.username) like lower(concat('%',:q,'%')) or lower(u.email) like lower(concat('%',:q,'%')) or lower(u.displayName) like lower(concat('%',:q,'%'))")
    Page<User> search(@Param("q") String q, Pageable pageable);
}
interface RoleRepo extends JpaRepository<Role, Long> { Optional<Role> findByCode(String code); }
interface PermissionRepo extends JpaRepository<Permission, Long> { Optional<Permission> findByCode(String code); }
interface CategoryRepo extends JpaRepository<Category, Long> {
    Optional<Category> findByName(String name);
    List<Category> findByStatusOrderBySortOrderAscNameAsc(Enums.CategoryStatus status);
}
interface ResourceRepo extends JpaRepository<ManagedResource, Long> {
    @Query("select r from ManagedResource r left join r.categoryRef c where (:category is null or r.category=:category or c.name=:category) and (:q is null or lower(r.name) like lower(concat('%',:q,'%')))")
    Page<ManagedResource> search(@Param("q") String q, @Param("category") String category, Pageable pageable);
    @Query("select coalesce(r.category, 'Uncategorized'), count(r) from ManagedResource r group by coalesce(r.category, 'Uncategorized') order by count(r) desc")
    List<Object[]> countByCategoryGrouped();
    @Query("select r.status, count(r) from ManagedResource r group by r.status")
    List<Object[]> countByStatusGrouped();
}
interface BookingRepo extends JpaRepository<Booking, Long> {
    Page<Booking> findByUserId(Long userId, Pageable pageable);
    boolean existsByResourceIdAndStatusInAndStartTimeLessThanAndEndTimeGreaterThan(Long resourceId, Collection<Enums.BookingStatus> statuses, Instant end, Instant start);
    @Query("select function('date', b.createdAt), count(b) from Booking b where b.createdAt >= :start group by function('date', b.createdAt) order by function('date', b.createdAt)")
    List<Object[]> countCreatedByDay(@Param("start") Instant start);
    @Query("select b.status, count(b) from Booking b group by b.status")
    List<Object[]> countByStatusGrouped();
}
interface ReservationStatusHistoryRepo extends JpaRepository<ReservationStatusHistory, Long> { List<ReservationStatusHistory> findByBookingIdOrderByChangedAtAsc(Long bookingId); }
interface OrderRepo extends JpaRepository<CustomerOrder, Long> {
    Page<CustomerOrder> findByUserId(Long userId, Pageable pageable);
    long countByBusinessStatus(Enums.BusinessStatus status);
    @Query("select coalesce(sum(o.totalAmount),0) from CustomerOrder o where o.paymentStatus='PAID'")
    java.math.BigDecimal paidRevenue();
    @Query("select function('date', o.createdAt), count(o), coalesce(sum(o.totalAmount),0) from CustomerOrder o where o.createdAt >= :start group by function('date', o.createdAt) order by function('date', o.createdAt)")
    List<Object[]> summarizeCreatedByDay(@Param("start") Instant start);
    @Query("select o.businessStatus, count(o) from CustomerOrder o group by o.businessStatus")
    List<Object[]> countByBusinessStatusGrouped();
}
interface RentalRepo extends JpaRepository<Rental, Long> { Page<Rental> findByUserId(Long userId, Pageable pageable); }
interface TaskRepo extends JpaRepository<Task, Long> {
    Page<Task> findByAssigneeId(Long assigneeId, Pageable pageable);
    @Query("select t from Task t where (:status is null or t.status=:status) and (:type is null or t.type=:type) and (:assigneeId is null or t.assignee.id=:assigneeId)")
    Page<Task> search(@Param("status") Enums.TaskStatus status, @Param("type") String type, @Param("assigneeId") Long assigneeId, Pageable pageable);
    long countByStatus(Enums.TaskStatus status);
    @Query("select function('date', t.createdAt), count(t) from Task t where t.createdAt >= :start group by function('date', t.createdAt) order by function('date', t.createdAt)")
    List<Object[]> countCreatedByDay(@Param("start") Instant start);
    @Query("select t.status, count(t) from Task t group by t.status")
    List<Object[]> countByStatusGrouped();
    @Query("select t.type, count(t) from Task t group by t.type order by count(t) desc")
    List<Object[]> countByTypeGrouped();
}
interface TaskNoteRepo extends JpaRepository<TaskNote, Long> { List<TaskNote> findByTaskIdOrderByCreatedAtAsc(Long taskId); }
interface WalletRepo extends JpaRepository<Wallet, Long> { Optional<Wallet> findByUserId(Long userId); }
interface WalletTxRepo extends JpaRepository<WalletTransaction, Long> { Page<WalletTransaction> findByWalletUserId(Long userId, Pageable pageable); }
interface ForumPostRepo extends JpaRepository<ForumPost, Long> { Page<ForumPost> findByDeletedFalse(Pageable pageable); Page<ForumPost> findByAuthorIdAndDeletedFalse(Long authorId, Pageable pageable); }
interface ForumCommentRepo extends JpaRepository<ForumComment, Long> { List<ForumComment> findByPostIdAndDeletedFalseOrderByCreatedAtAsc(Long postId); }
interface ForumLikeRepo extends JpaRepository<ForumLike, Long> { Optional<ForumLike> findByPostIdAndUserId(Long postId, Long userId); long countByPostId(Long postId); }
interface FeedbackRepo extends JpaRepository<Feedback, Long> { Page<Feedback> findByUserId(Long userId, Pageable pageable); long countByStatus(Enums.FeedbackStatus status); }
interface ReviewRepo extends JpaRepository<Review, Long> {
    Page<Review> findByOwnerId(Long ownerId, Pageable pageable);
    Page<Review> findByStatus(Enums.ReviewStatus status, Pageable pageable);
    Page<Review> findByTargetTypeAndTargetIdAndStatus(String targetType, Long targetId, Enums.ReviewStatus status, Pageable pageable);
    long countByStatus(Enums.ReviewStatus status);
    @Query("select r.status, count(r) from Review r group by r.status")
    List<Object[]> countByStatusGrouped();
}
interface NotificationRepo extends JpaRepository<InAppNotification, Long> {
    Page<InAppNotification> findByUserIdOrderByCreatedAtDesc(Long userId, Pageable pageable);
    long countByUserIdAndReadFalse(Long userId);
    List<InAppNotification> findByUserIdAndReadFalse(Long userId);
}
interface AnnouncementRepo extends JpaRepository<Announcement, Long> { Page<Announcement> findByPublishedTrue(Pageable pageable); long countByPublishedTrue(); }
interface BannerRepo extends JpaRepository<Banner, Long> { List<Banner> findByEnabledTrueOrderBySortOrderAsc(); long countByEnabledTrue(); }
interface MediaAssetRepo extends JpaRepository<MediaAsset, Long> {
    Page<MediaAsset> findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(String ownerType, Long ownerId, String slotName, Pageable pageable);
    Page<MediaAsset> findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(String ownerType, Long ownerId, Pageable pageable);
    Page<MediaAsset> findByOwnerTypeAndSlotNameOrderByOwnerIdAscSortOrderAsc(String ownerType, String slotName, Pageable pageable);
    Page<MediaAsset> findByOwnerTypeOrderByOwnerIdAscSlotNameAscSortOrderAsc(String ownerType, Pageable pageable);
    Page<MediaAsset> findBySlotNameOrderByOwnerTypeAscOwnerIdAscSortOrderAsc(String slotName, Pageable pageable);
    List<MediaAsset> findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(String ownerType, Long ownerId, String slotName);
    List<MediaAsset> findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(String ownerType, Long ownerId);
}
