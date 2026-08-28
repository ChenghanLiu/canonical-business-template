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

@RestController @RequestMapping("/api/rentals")
class RentalController {
    private final OperationsService ops; private final RentalRepo rentals;
    RentalController(OperationsService ops, RentalRepo rentals) { this.ops = ops; this.rentals = rentals; }
    @PostMapping @PreAuthorize("hasAuthority('RENTAL_CREATE')") ApiResponse<Rental> create(@RequestBody RentalRequest req) { return ApiResponse.ok(ops.createRental(req)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('RENTAL_CREATE')") ApiResponse<Page<Rental>> mine(Pageable pageable) { return ApiResponse.ok(rentals.findByUserId(Current.user().id, pageable)); }
    @GetMapping @PreAuthorize("hasAuthority('RENTAL_MANAGE')") ApiResponse<Page<Rental>> all(Pageable pageable) { return ApiResponse.ok(rentals.findAll(pageable)); }
    @PostMapping("/{id}/status/{status}") @PreAuthorize("hasAuthority('RENTAL_MANAGE')") ApiResponse<Rental> status(@PathVariable Long id, @PathVariable Enums.RentalStatus status) { return ApiResponse.ok(ops.transitionRental(id, status)); }
}
