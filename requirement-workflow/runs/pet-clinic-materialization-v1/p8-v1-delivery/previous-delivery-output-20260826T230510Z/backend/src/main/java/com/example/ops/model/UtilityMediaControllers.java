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

@RestController
class UtilityController {
    private final OperationsService ops; private final DashboardService dashboard; private final UploadService upload; private final Path uploadRoot;
    UtilityController(OperationsService ops, DashboardService dashboard, UploadService upload, @Value("${app.upload-dir}") String uploadDir) { this.ops = ops; this.dashboard = dashboard; this.upload = upload; this.uploadRoot = Paths.get(uploadDir); }
    @GetMapping("/api/admin/dashboard") @PreAuthorize("hasAuthority('DASHBOARD_READ')") ApiResponse<Map<String, Object>> dashboard() { return ApiResponse.ok(dashboard.dashboard()); }
    @PostMapping("/api/files") @PreAuthorize("isAuthenticated()") ApiResponse<Map<String, String>> file(@RequestParam MultipartFile file) throws Exception { return ApiResponse.ok(upload.save(file)); }
    @GetMapping("/uploads/{name}") ResponseEntity<Resource> upload(@PathVariable String name) throws Exception {
        if (!Path.of(name).getFileName().toString().equals(name)) throw new IllegalArgumentException("Invalid file name");
        Path resolved = uploadRoot.resolve(name).normalize();
        if (!resolved.startsWith(uploadRoot.normalize())) throw new IllegalArgumentException("Invalid file path");
        if (!Files.exists(resolved) || !Files.isRegularFile(resolved)) return ResponseEntity.notFound().build();
        Resource r = new FileSystemResource(resolved);
        String type = Optional.ofNullable(Files.probeContentType(resolved)).orElse(MediaType.APPLICATION_OCTET_STREAM_VALUE);
        return ResponseEntity.ok().contentType(MediaType.parseMediaType(type)).cacheControl(CacheControl.noCache()).body(r);
    }
}

@RestController @RequestMapping("/api/media") @PreAuthorize("isAuthenticated()")
class MediaController {
    private final UploadService upload; private final MediaAssetRepo media;
    MediaController(UploadService upload, MediaAssetRepo media) { this.upload = upload; this.media = media; }
    @GetMapping @PreAuthorize("hasAnyAuthority('MEDIA_MANAGE','BANNER_MANAGE','ANNOUNCEMENT_MANAGE','RESOURCE_MANAGE','USER_MANAGE')")
    ApiResponse<Page<MediaAsset>> list(@RequestParam(required = false) String ownerType, @RequestParam(required = false) Long ownerId, @RequestParam(required = false) String slotName, Pageable pageable) {
        return ApiResponse.ok(upload.list(ownerType, ownerId, slotName, pageable));
    }
    @GetMapping("/owned")
    ApiResponse<List<MediaAsset>> owned(@RequestParam String ownerType, @RequestParam Long ownerId, @RequestParam(required = false) String slotName) { return ApiResponse.ok(upload.listOwned(ownerType, ownerId, slotName)); }
    @PostMapping
    ApiResponse<MediaAsset> upload(@RequestParam MultipartFile file, @RequestParam(required = false) String altText, @RequestParam(required = false) String caption, @RequestParam(defaultValue = "general") String slotName, @RequestParam(required = false) String ownerType, @RequestParam(required = false) Long ownerId) throws Exception {
        return ApiResponse.ok(upload.saveAsset(file, altText, caption, slotName, ownerType, ownerId));
    }
    @PutMapping("/{id}") @PreAuthorize("hasAnyAuthority('MEDIA_MANAGE','BANNER_MANAGE','ANNOUNCEMENT_MANAGE','RESOURCE_MANAGE','USER_MANAGE')")
    ApiResponse<MediaAsset> update(@PathVariable Long id, @RequestBody MediaAssetUpdateRequest req) { return ApiResponse.ok(upload.update(id, req)); }
    @DeleteMapping("/{id}") @PreAuthorize("hasAnyAuthority('MEDIA_MANAGE','BANNER_MANAGE','ANNOUNCEMENT_MANAGE','RESOURCE_MANAGE','USER_MANAGE')")
    ApiResponse<Void> delete(@PathVariable Long id) throws Exception { upload.delete(id); return ApiResponse.ok(null); }
}
