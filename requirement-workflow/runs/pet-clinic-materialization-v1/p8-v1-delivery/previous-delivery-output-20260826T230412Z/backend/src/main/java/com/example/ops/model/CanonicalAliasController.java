package com.example.ops.model;

import com.example.ops.common.ApiResponse;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * Canonical API aliases preserve the working reference runtime behavior while
 * exposing the stable vocabulary used by the new conversion pipeline.
 */
@RestController
class CanonicalAliasController {
    private final OperationsService ops;
    private final ResourceRepo resources;
    private final BookingRepo bookings;
    private final OrderRepo orders;
    private final ReservationStatusHistoryRepo history;

    CanonicalAliasController(OperationsService ops, ResourceRepo resources, BookingRepo bookings, OrderRepo orders, ReservationStatusHistoryRepo history) {
        this.ops = ops;
        this.resources = resources;
        this.bookings = bookings;
        this.orders = orders;
        this.history = history;
    }

    @GetMapping("/api/catalog")
    @PreAuthorize("hasAuthority('RESOURCE_READ')")
    ApiResponse<Page<ManagedResource>> catalog(@RequestParam(required = false) String q, @RequestParam(required = false) String category, Pageable pageable) {
        return ApiResponse.ok(resources.search(RequestParams.blankToNull(q), RequestParams.blankToNull(category), pageable));
    }

    @PostMapping("/api/catalog")
    @PreAuthorize("hasAuthority('RESOURCE_MANAGE')")
    ApiResponse<ManagedResource> createCatalogItem(@RequestBody ResourceRequest req) {
        return ApiResponse.ok(ops.saveResource(null, req));
    }

    @PutMapping("/api/catalog/{id}")
    @PreAuthorize("hasAuthority('RESOURCE_MANAGE')")
    ApiResponse<ManagedResource> updateCatalogItem(@PathVariable Long id, @RequestBody ResourceRequest req) {
        return ApiResponse.ok(ops.saveResource(id, req));
    }

    @GetMapping("/api/reservations")
    @PreAuthorize("hasAuthority('BOOKING_READ_ALL')")
    ApiResponse<Page<Booking>> reservations(Pageable pageable) {
        return ApiResponse.ok(bookings.findAll(pageable));
    }

    @GetMapping("/api/reservations/mine")
    @PreAuthorize("hasAuthority('BOOKING_READ_OWN')")
    ApiResponse<Page<Booking>> myReservations(Pageable pageable) {
        return ApiResponse.ok(bookings.findByUserId(Current.user().id, pageable));
    }

    @PostMapping("/api/reservations")
    @PreAuthorize("hasAuthority('BOOKING_CREATE')")
    ApiResponse<Booking> createReservation(@RequestBody BookingRequest req) {
        return ApiResponse.ok(ops.createBooking(req));
    }

    @PostMapping("/api/reservations/{id}/approve")
    @PreAuthorize("hasAuthority('BOOKING_APPROVE')")
    ApiResponse<Booking> approveReservation(@PathVariable Long id, @RequestBody DecisionRequest req) {
        return ApiResponse.ok(ops.decideBooking(id, true, req));
    }

    @PostMapping("/api/reservations/{id}/reject")
    @PreAuthorize("hasAuthority('BOOKING_APPROVE')")
    ApiResponse<Booking> rejectReservation(@PathVariable Long id, @RequestBody DecisionRequest req) {
        return ApiResponse.ok(ops.decideBooking(id, false, req));
    }

    @PostMapping("/api/reservations/{id}/activate")
    @PreAuthorize("hasAuthority('BOOKING_APPROVE')")
    ApiResponse<Booking> activateReservation(@PathVariable Long id, @RequestBody(required = false) DecisionRequest req) {
        return ApiResponse.ok(ops.activateBooking(id, req));
    }

    @PostMapping("/api/reservations/{id}/complete")
    @PreAuthorize("hasAuthority('BOOKING_APPROVE')")
    ApiResponse<Booking> completeReservation(@PathVariable Long id, @RequestBody(required = false) DecisionRequest req) {
        return ApiResponse.ok(ops.completeBooking(id, req));
    }

    @PostMapping("/api/reservations/{id}/cancel")
    @PreAuthorize("hasAnyAuthority('BOOKING_CREATE','BOOKING_APPROVE')")
    ApiResponse<Booking> cancelReservation(@PathVariable Long id) {
        return ApiResponse.ok(ops.cancelBooking(id));
    }

    @GetMapping("/api/reservations/{id}/history")
    @PreAuthorize("hasAnyAuthority('BOOKING_READ_ALL','BOOKING_READ_OWN')")
    ApiResponse<List<ReservationStatusHistory>> reservationHistory(@PathVariable Long id) {
        return ApiResponse.ok(history.findByBookingIdOrderByChangedAtAsc(id));
    }

    @GetMapping("/api/canonical-orders")
    @PreAuthorize("hasAuthority('ORDER_MANAGE')")
    ApiResponse<Page<CustomerOrder>> canonicalOrders(Pageable pageable) {
        return ApiResponse.ok(orders.findAll(pageable));
    }
}
