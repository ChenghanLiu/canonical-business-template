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

@RestController @RequestMapping("/api/reviews")
class ReviewController {
    private final ReviewService reviews;
    ReviewController(ReviewService reviews) { this.reviews = reviews; }
    @GetMapping("/public") ApiResponse<Page<Review>> publicReviews(@RequestParam String targetType, @RequestParam Long targetId, Pageable pageable) { return ApiResponse.ok(reviews.publicFor(targetType, targetId, pageable)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('REVIEW_CREATE_OWN')") ApiResponse<Page<Review>> mine(Pageable pageable) { return ApiResponse.ok(reviews.own(pageable)); }
    @GetMapping("/eligible-targets") @PreAuthorize("hasAuthority('REVIEW_CREATE_OWN')") ApiResponse<List<ReviewTargetOption>> targets() { return ApiResponse.ok(reviews.eligibleTargets()); }
    @PostMapping @PreAuthorize("hasAuthority('REVIEW_CREATE_OWN')") ApiResponse<Review> create(@RequestBody ReviewRequest req) { return ApiResponse.ok(reviews.create(req)); }
    @PutMapping("/{id}") @PreAuthorize("hasAuthority('REVIEW_CREATE_OWN')") ApiResponse<Review> update(@PathVariable Long id, @RequestBody ReviewRequest req) { return ApiResponse.ok(reviews.updateOwn(id, req)); }
    @DeleteMapping("/{id}") @PreAuthorize("hasAuthority('REVIEW_CREATE_OWN')") ApiResponse<Void> delete(@PathVariable Long id) throws Exception { reviews.deleteOwn(id); return ApiResponse.ok(null); }
    @GetMapping("/moderation") @PreAuthorize("hasAuthority('REVIEW_MODERATE')") ApiResponse<Page<Review>> moderation(@RequestParam(required = false) Enums.ReviewStatus status, Pageable pageable) { return ApiResponse.ok(reviews.moderation(status, pageable)); }
    @PostMapping("/{id}/moderate") @PreAuthorize("hasAuthority('REVIEW_MODERATE')") ApiResponse<Review> moderate(@PathVariable Long id, @RequestBody ReviewModerationRequest req) { return ApiResponse.ok(reviews.moderate(id, req)); }
}
