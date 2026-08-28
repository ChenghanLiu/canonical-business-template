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

@RestController @RequestMapping("/api/content")
class ContentController {
    private final AnnouncementRepo announcements; private final BannerRepo banners; private final OperationsService ops;
    ContentController(AnnouncementRepo announcements, BannerRepo banners, OperationsService ops) { this.announcements = announcements; this.banners = banners; this.ops = ops; }
    @GetMapping("/announcements") @PreAuthorize("hasAuthority('ANNOUNCEMENT_MANAGE')") ApiResponse<Page<Announcement>> announcements(Pageable pageable) { return ApiResponse.ok(announcements.findAll(pageable)); }
    @PostMapping("/announcements") @PreAuthorize("hasAuthority('ANNOUNCEMENT_MANAGE')") ApiResponse<Announcement> saveAnnouncement(@RequestBody AnnouncementRequest req) { return ApiResponse.ok(ops.saveAnnouncement(null, req)); }
    @PutMapping("/announcements/{id}") @PreAuthorize("hasAuthority('ANNOUNCEMENT_MANAGE')") ApiResponse<Announcement> updateAnnouncement(@PathVariable Long id, @RequestBody AnnouncementRequest req) { return ApiResponse.ok(ops.saveAnnouncement(id, req)); }
    @DeleteMapping("/announcements/{id}") @PreAuthorize("hasAuthority('ANNOUNCEMENT_MANAGE')") ApiResponse<Void> deleteAnnouncement(@PathVariable Long id) throws Exception { ops.deleteAnnouncement(id); return ApiResponse.ok(null); }
    @GetMapping("/banners") @PreAuthorize("hasAuthority('BANNER_MANAGE')") ApiResponse<List<Banner>> banners() { return ApiResponse.ok(banners.findAll()); }
    @PostMapping("/banners") @PreAuthorize("hasAuthority('BANNER_MANAGE')") ApiResponse<Banner> saveBanner(@RequestBody BannerRequest req) { return ApiResponse.ok(ops.saveBanner(null, req)); }
    @PutMapping("/banners/{id}") @PreAuthorize("hasAuthority('BANNER_MANAGE')") ApiResponse<Banner> updateBanner(@PathVariable Long id, @RequestBody BannerRequest req) { return ApiResponse.ok(ops.saveBanner(id, req)); }
    @DeleteMapping("/banners/{id}") @PreAuthorize("hasAuthority('BANNER_MANAGE')") ApiResponse<Void> deleteBanner(@PathVariable Long id) throws Exception { ops.deleteBanner(id); return ApiResponse.ok(null); }
}
