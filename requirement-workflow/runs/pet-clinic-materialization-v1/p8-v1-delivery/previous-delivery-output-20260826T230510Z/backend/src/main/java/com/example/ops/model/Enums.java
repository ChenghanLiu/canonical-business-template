package com.example.ops.model;

public class Enums {
    public enum ResourceStatus { ACTIVE, INACTIVE, MAINTENANCE }
    public enum CategoryStatus { ACTIVE, INACTIVE }
    public enum BookingStatus { PENDING, APPROVED, ACTIVE, REJECTED, CANCELLED, COMPLETED }
    public enum PaymentStatus { UNPAID, PAID, REFUNDED }
    public enum BusinessStatus { CREATED, PROCESSING, PAID, FULFILLED, COMPLETED, CANCELLED, REFUNDED }
    public enum RentalStatus { CREATED, PAID, ACTIVE, RETURNED, OVERDUE, COMPLETED, CANCELLED }
    public enum FeedbackStatus { OPEN, PROCESSING, IN_PROGRESS, RESOLVED, CLOSED }
    public enum WalletTxType { RECHARGE, DEBIT, REFUND, DEPOSIT_REFUND }
    public enum TaskStatus { PENDING, IN_PROGRESS, COMPLETED, CANCELLED, ISSUE_REPORTED }
    public enum TaskPriority { LOW, NORMAL, HIGH, URGENT }
    public enum ReviewStatus { PENDING, VISIBLE, HIDDEN, REJECTED }
}
