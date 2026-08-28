package com.example.ops.model;

import com.example.ops.common.ApiResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.*;
import org.springframework.data.domain.*;
import org.springframework.http.*;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.nio.file.*;
import java.util.*;

@RestController @RequestMapping("/api/bookings")
class BookingController {
    private final OperationsService ops; private final BookingRepo bookings; private final ReservationStatusHistoryRepo history;
    BookingController(OperationsService ops, BookingRepo bookings, ReservationStatusHistoryRepo history) { this.ops = ops; this.bookings = bookings; this.history = history; }
    @PostMapping @PreAuthorize("hasAuthority('BOOKING_CREATE')") ApiResponse<Booking> create(@RequestBody BookingRequest req) { return ApiResponse.ok(ops.createBooking(req)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('BOOKING_READ_OWN')") ApiResponse<Page<Booking>> mine(Pageable pageable) { return ApiResponse.ok(bookings.findByUserId(Current.user().id, pageable)); }
    @GetMapping @PreAuthorize("hasAuthority('BOOKING_READ_ALL')") ApiResponse<Page<Booking>> all(Pageable pageable) { return ApiResponse.ok(bookings.findAll(pageable)); }
    @PostMapping("/{id}/approve") @PreAuthorize("hasAuthority('BOOKING_APPROVE')") ApiResponse<Booking> approve(@PathVariable Long id, @RequestBody DecisionRequest req) { return ApiResponse.ok(ops.decideBooking(id, true, req)); }
    @PostMapping("/{id}/reject") @PreAuthorize("hasAuthority('BOOKING_APPROVE')") ApiResponse<Booking> reject(@PathVariable Long id, @RequestBody DecisionRequest req) { return ApiResponse.ok(ops.decideBooking(id, false, req)); }
    @PostMapping("/{id}/activate") @PreAuthorize("hasAuthority('BOOKING_APPROVE')") ApiResponse<Booking> activate(@PathVariable Long id, @RequestBody(required = false) DecisionRequest req) { return ApiResponse.ok(ops.activateBooking(id, req)); }
    @PostMapping("/{id}/complete") @PreAuthorize("hasAuthority('BOOKING_APPROVE')") ApiResponse<Booking> complete(@PathVariable Long id, @RequestBody(required = false) DecisionRequest req) { return ApiResponse.ok(ops.completeBooking(id, req)); }
    @PostMapping("/{id}/cancel") @PreAuthorize("hasAuthority('BOOKING_CREATE')") ApiResponse<Booking> cancel(@PathVariable Long id) { return ApiResponse.ok(ops.cancelBooking(id)); }
    @GetMapping("/{id}/history") @PreAuthorize("hasAnyAuthority('BOOKING_READ_ALL','BOOKING_READ_OWN')") ApiResponse<List<ReservationStatusHistory>> history(@PathVariable Long id) { return ApiResponse.ok(history.findByBookingIdOrderByChangedAtAsc(id)); }
}

@RestController @RequestMapping("/api/orders")
class OrderController {
    private final OperationsService ops; private final OrderRepo orders;
    OrderController(OperationsService ops, OrderRepo orders) { this.ops = ops; this.orders = orders; }
    @PostMapping @PreAuthorize("hasAuthority('ORDER_CREATE')") ApiResponse<CustomerOrder> create(@RequestBody OrderRequest req) { return ApiResponse.ok(ops.createOrder(req)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('ORDER_CREATE')") ApiResponse<Page<CustomerOrder>> mine(Pageable pageable) { return ApiResponse.ok(orders.findByUserId(Current.user().id, pageable)); }
    @GetMapping @PreAuthorize("hasAuthority('ORDER_MANAGE')") ApiResponse<Page<CustomerOrder>> all(Pageable pageable) { return ApiResponse.ok(orders.findAll(pageable)); }
    @PostMapping("/{id}/pay-demo") @PreAuthorize("hasAnyAuthority('ORDER_CREATE','ORDER_MANAGE')") ApiResponse<CustomerOrder> pay(@PathVariable Long id) { return ApiResponse.ok(ops.markOrderPaid(id)); }
    @PostMapping("/{id}/fulfill") @PreAuthorize("hasAuthority('ORDER_MANAGE')") ApiResponse<CustomerOrder> fulfill(@PathVariable Long id) { return ApiResponse.ok(ops.fulfillOrder(id)); }
    @PostMapping("/{id}/complete") @PreAuthorize("hasAuthority('ORDER_MANAGE')") ApiResponse<CustomerOrder> complete(@PathVariable Long id) { return ApiResponse.ok(ops.completeOrder(id)); }
    @PostMapping("/{id}/cancel") @PreAuthorize("hasAuthority('ORDER_MANAGE')") ApiResponse<CustomerOrder> cancel(@PathVariable Long id) { return ApiResponse.ok(ops.cancelOrder(id)); }
    @PostMapping("/{id}/refund-demo") @PreAuthorize("hasAuthority('ORDER_MANAGE')") ApiResponse<CustomerOrder> refund(@PathVariable Long id) { return ApiResponse.ok(ops.refundOrder(id)); }
}
