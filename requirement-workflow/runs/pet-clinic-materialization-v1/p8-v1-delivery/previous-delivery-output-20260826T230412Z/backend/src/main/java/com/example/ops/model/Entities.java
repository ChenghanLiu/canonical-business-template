package com.example.ops.model;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.*;

@MappedSuperclass
abstract class AuditedEntity {
    @Column(nullable = false, updatable = false) Instant createdAt = Instant.now();
    @Column(nullable = false) Instant updatedAt = Instant.now();
    @PrePersist void prePersist() { createdAt = Instant.now(); updatedAt = createdAt; }
    @PreUpdate void preUpdate() { updatedAt = Instant.now(); }
}

@Entity @Table(name = "users")
class User extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 80) public String username;
    @Column(nullable = false, unique = true, length = 160) public String email;
    @JsonIgnore @Column(nullable = false) public String passwordHash;
    @Column(nullable = false) public String displayName;
    @Column(nullable = false) public boolean enabled = true;
    public String phone;
    @ManyToMany(fetch = FetchType.EAGER)
    @JoinTable(name = "user_roles", joinColumns = @JoinColumn(name = "user_id"), inverseJoinColumns = @JoinColumn(name = "role_id"))
    public Set<Role> roles = new LinkedHashSet<>();
}

@Entity @Table(name = "roles")
class Role {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 80) public String code;
    @Column(nullable = false, length = 120) public String name;
    public String description;
    @ManyToMany(fetch = FetchType.EAGER)
    @JoinTable(name = "role_permissions", joinColumns = @JoinColumn(name = "role_id"), inverseJoinColumns = @JoinColumn(name = "permission_id"))
    public Set<Permission> permissions = new LinkedHashSet<>();
}

@Entity @Table(name = "permissions")
class Permission {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 120) public String code;
    @Column(nullable = false) public String description;
}

@Entity @Table(name = "resources", indexes = @Index(name = "idx_resource_name", columnList = "name"))
class ManagedResource extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false) public String name;
    @Column(nullable = false) public String category;
    @ManyToOne public Category categoryRef;
    public String summary;
    @Column(columnDefinition = "text") public String description;
    public String imageUrl;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.ResourceStatus status = Enums.ResourceStatus.ACTIVE;
    public BigDecimal displayPrice;
    public Integer capacity;
    public Integer stock;
    @Column(nullable = false) public int totalQuantity = 0;
    @Column(nullable = false) public int availableQuantity = 0;
}

@Entity @Table(name = "bookings")
class Booking extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User user;
    @ManyToOne(optional = false) public ManagedResource resource;
    @Column(nullable = false) public Instant startTime;
    @Column(nullable = false) public Instant endTime;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.BookingStatus status = Enums.BookingStatus.PENDING;
    public BigDecimal amount = BigDecimal.ZERO;
    public String notes;
    public String decisionNote;
}

@Entity @Table(name = "categories")
class Category extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true) public String name;
    @Column(columnDefinition = "text") public String description;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.CategoryStatus status = Enums.CategoryStatus.ACTIVE;
    @Column(nullable = false) public int sortOrder = 0;
    @ManyToOne public Category parentCategory;
}

@Entity @Table(name = "reservation_status_history", indexes = @Index(name = "idx_reservation_history_booking", columnList = "booking_id,changed_at"))
class ReservationStatusHistory {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public Booking booking;
    @Enumerated(EnumType.STRING) public Enums.BookingStatus fromStatus;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.BookingStatus toStatus;
    @ManyToOne(optional = false) public User changedBy;
    @Column(nullable = false) public Instant changedAt = Instant.now();
    public String note;
}

@Entity @Table(name = "orders")
class CustomerOrder extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true) public String orderNumber;
    @ManyToOne(optional = false) public User user;
    @Column(nullable = false) public BigDecimal totalAmount = BigDecimal.ZERO;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.PaymentStatus paymentStatus = Enums.PaymentStatus.UNPAID;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.BusinessStatus businessStatus = Enums.BusinessStatus.CREATED;
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true, fetch = FetchType.EAGER) public List<OrderItem> items = new ArrayList<>();
}

@Entity @Table(name = "order_items")
class OrderItem {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @JsonIgnore @ManyToOne(optional = false) public CustomerOrder order;
    public Long resourceId;
    @Column(nullable = false) public String itemName;
    @Column(nullable = false) public int quantity;
    @Column(nullable = false) public BigDecimal unitPrice;
}

@Entity @Table(name = "rentals")
class Rental extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User user;
    @ManyToOne(optional = false) public ManagedResource resource;
    @Column(nullable = false) public Instant rentalStart;
    @Column(nullable = false) public Instant expectedEnd;
    public Instant actualReturnTime;
    public BigDecimal rentalPrice = BigDecimal.ZERO;
    public BigDecimal deposit = BigDecimal.ZERO;
    public BigDecimal depositRefundAmount = BigDecimal.ZERO;
    public String refundNote;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.RentalStatus status = Enums.RentalStatus.CREATED;
}

@Entity @Table(name = "tasks", indexes = {
        @Index(name = "idx_task_status", columnList = "status"),
        @Index(name = "idx_task_assignee", columnList = "assignee_id")
})
class Task extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, length = 80) public String type;
    @Column(nullable = false) public String title;
    @Column(columnDefinition = "text") public String description;
    @ManyToOne public User assignee;
    @ManyToOne(optional = false) public User createdBy;
    public String relatedEntityType;
    public Long relatedEntityId;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.TaskPriority priority = Enums.TaskPriority.NORMAL;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.TaskStatus status = Enums.TaskStatus.PENDING;
    public Instant scheduledAt;
    public Instant dueAt;
    public Instant startedAt;
    public Instant completedAt;
    @Column(columnDefinition = "text") public String note;
}

@Entity @Table(name = "task_notes", indexes = @Index(name = "idx_task_note_task", columnList = "task_id,created_at"))
class TaskNote extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public Task task;
    @ManyToOne(optional = false) public User author;
    @Column(nullable = false, columnDefinition = "text") public String note;
}

@Entity @Table(name = "wallets")
class Wallet {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @OneToOne(optional = false) public User user;
    @Column(nullable = false) public BigDecimal balance = BigDecimal.ZERO;
}

@Entity @Table(name = "wallet_transactions")
class WalletTransaction extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @JsonIgnore @ManyToOne(optional = false) public Wallet wallet;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.WalletTxType type;
    @Column(nullable = false) public BigDecimal amount;
    public String note;
}

@Entity @Table(name = "forum_posts")
class ForumPost extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User author;
    @Column(nullable = false) public String title;
    @Column(nullable = false, columnDefinition = "text") public String content;
    public String imageUrl;
    @Column(nullable = false) public boolean deleted = false;
}

@Entity @Table(name = "forum_comments")
class ForumComment extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public ForumPost post;
    @ManyToOne(optional = false) public User author;
    @JsonIgnore @ManyToOne public ForumComment parent;
    @Column(nullable = false, columnDefinition = "text") public String content;
    @Column(nullable = false) public boolean deleted = false;
}

@Entity @Table(name = "forum_likes", uniqueConstraints = @UniqueConstraint(columnNames = {"post_id", "user_id"}))
class ForumLike {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public ForumPost post;
    @ManyToOne(optional = false) public User user;
}

@Entity @Table(name = "feedback")
class Feedback extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User user;
    @Column(nullable = false) public String subject;
    @Column(nullable = false, columnDefinition = "text") public String message;
    public String imageUrl;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.FeedbackStatus status = Enums.FeedbackStatus.OPEN;
    @Column(columnDefinition = "text") public String reply;
}

@Entity @Table(name = "reviews", indexes = @Index(name = "idx_review_target", columnList = "target_type,target_id,status"))
class Review extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User owner;
    @Column(nullable = false, length = 80) public String targetType;
    @Column(nullable = false) public Long targetId;
    @Column(nullable = false) public int rating;
    @Column(nullable = false, columnDefinition = "text") public String text;
    @Enumerated(EnumType.STRING) @Column(nullable = false) public Enums.ReviewStatus status = Enums.ReviewStatus.PENDING;
}

@Entity @Table(name = "in_app_notifications", indexes = {
        @Index(name = "idx_notification_user_read", columnList = "user_id,read_flag,created_at"),
        @Index(name = "idx_notification_related", columnList = "related_entity_type,related_entity_id")
})
class InAppNotification {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @ManyToOne(optional = false) public User user;
    @Column(nullable = false, length = 80) public String type;
    @Column(nullable = false) public String title;
    @Column(nullable = false, columnDefinition = "text") public String message;
    @Column(name = "read_flag", nullable = false) public boolean read = false;
    public String relatedEntityType;
    public Long relatedEntityId;
    @Column(nullable = false, updatable = false) public Instant createdAt = Instant.now();
}

@Entity @Table(name = "announcements")
class Announcement extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false) public String title;
    @Column(nullable = false, columnDefinition = "text") public String content;
    @Column(nullable = false) public boolean published = false;
}

@Entity @Table(name = "banners")
class Banner extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false) public String title;
    @Column(nullable = false) public String imageUrl;
    public String linkUrl;
    @Column(nullable = false) public int sortOrder = 0;
    @Column(nullable = false) public boolean enabled = true;
}

@Entity @Table(name = "media_assets", indexes = {
        @Index(name = "idx_media_context", columnList = "owner_type,owner_id,slot_name,sort_order"),
        @Index(name = "idx_media_created", columnList = "created_at")
})
class MediaAsset extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false) public String fileName;
    @Column(nullable = false) public String originalName;
    @Column(nullable = false) public String storagePath;
    @Column(nullable = false) public String publicUrl;
    @Column(nullable = false, length = 120) public String mimeType;
    @Column(nullable = false) public long fileSize;
    public String altText;
    public String caption;
    @Column(nullable = false) public int sortOrder = 0;
    public String ownerType;
    public Long ownerId;
    public String slotName;
    @Column(nullable = false) public boolean cover = false;
}
