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

@RestController @RequestMapping("/api/notifications") @PreAuthorize("hasAuthority('NOTIFICATION_READ_OWN')")
class NotificationController {
    private final NotificationService notifications;
    NotificationController(NotificationService notifications) { this.notifications = notifications; }
    @GetMapping ApiResponse<Page<InAppNotification>> own(Pageable pageable) { return ApiResponse.ok(notifications.own(pageable)); }
    @GetMapping("/unread-count") ApiResponse<Map<String, Long>> unread() { return ApiResponse.ok(Map.of("count", notifications.unreadCount())); }
    @PostMapping("/{id}/read") ApiResponse<InAppNotification> read(@PathVariable Long id) { return ApiResponse.ok(notifications.markRead(id)); }
    @PostMapping("/read-all") ApiResponse<Void> all() { notifications.markAllRead(); return ApiResponse.ok(null); }
    @PostMapping("/admin") @PreAuthorize("hasAuthority('USER_MANAGE')") ApiResponse<InAppNotification> create(@RequestBody NotificationRequest req) { return ApiResponse.ok(notifications.create(req)); }
}
