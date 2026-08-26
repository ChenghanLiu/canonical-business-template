package com.example.ops.model;

import com.example.ops.common.ApiResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.*;
import org.springframework.data.domain.*;
import org.springframework.http.*;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import java.nio.file.*;
import java.util.*;

@RestController
class PublicController {
    private final ResourceRepo resources; private final AnnouncementRepo announcements; private final BannerRepo banners; private final UploadService upload; private final ModuleConfigService modules;
    PublicController(ResourceRepo resources, AnnouncementRepo announcements, BannerRepo banners, UploadService upload, ModuleConfigService modules) { this.resources = resources; this.announcements = announcements; this.banners = banners; this.upload = upload; this.modules = modules; }
    @GetMapping("/api/config") ApiResponse<Map<String, Object>> config(@Value("${app.registration-enabled}") boolean reg) { return ApiResponse.ok(Map.of("registrationEnabled", reg, "features", modules.modules().entrySet().stream().filter(Map.Entry::getValue).map(Map.Entry::getKey).toList(), "modules", modules.modules())); }
    @GetMapping("/api/public/resources") ApiResponse<Page<ManagedResource>> resources(@RequestParam(required = false) String q, @RequestParam(required = false) String category, Pageable pageable) { return ApiResponse.ok(resources.search(RequestParams.blankToNull(q), RequestParams.blankToNull(category), pageable)); }
    @GetMapping("/api/public/resources/{id}") ApiResponse<ManagedResource> resource(@PathVariable Long id) { return ApiResponse.ok(resources.findById(id).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Resource not found"))); }
    @GetMapping("/api/public/announcements") ApiResponse<Page<Announcement>> announcements(Pageable pageable) { return ApiResponse.ok(announcements.findByPublishedTrue(pageable)); }
    @GetMapping("/api/public/banners") ApiResponse<List<Banner>> banners() { return ApiResponse.ok(banners.findByEnabledTrueOrderBySortOrderAsc()); }
    @GetMapping("/api/public/media") ApiResponse<List<MediaAsset>> media(@RequestParam String ownerType, @RequestParam Long ownerId, @RequestParam(required = false) String slotName) { return ApiResponse.ok(upload.publicList(ownerType, ownerId, slotName)); }
}
