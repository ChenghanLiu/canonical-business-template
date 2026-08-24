package com.example.ops.model;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.*;
import java.util.*;

@Service
class UploadService {
    private final Path root; private final long maxBytes; private final String baseUrl; private final MediaAssetRepo media;
    private final ResourceRepo resources; private final BannerRepo banners; private final AnnouncementRepo announcements; private final ForumPostRepo posts; private final FeedbackRepo feedback; private final UserRepo users; private final ReviewRepo reviews; private final TaskRepo tasks;
    UploadService(@Value("${app.upload-dir}") String dir, @Value("${app.max-upload-bytes}") long maxBytes, @Value("${app.public-base-url}") String baseUrl, MediaAssetRepo media, ResourceRepo resources, BannerRepo banners, AnnouncementRepo announcements, ForumPostRepo posts, FeedbackRepo feedback, UserRepo users, ReviewRepo reviews, TaskRepo tasks) throws IOException {
        this.root = Paths.get(dir); this.maxBytes = maxBytes; this.baseUrl = Optional.ofNullable(baseUrl).orElse("").replaceAll("/+$", ""); this.media = media; this.resources = resources; this.banners = banners; this.announcements = announcements; this.posts = posts; this.feedback = feedback; this.users = users; Files.createDirectories(root);
        this.reviews = reviews; this.tasks = tasks;
    }
    Map<String, String> save(MultipartFile file) throws IOException {
        MediaAsset asset = saveAsset(file, null, null, "general", null, null);
        return Map.of("url", asset.publicUrl, "path", asset.storagePath, "id", asset.id.toString());
    }
    MediaAsset saveAsset(MultipartFile file, String altText, String caption, String slotName, String ownerType, Long ownerId) throws IOException {
        ownerType = normalize(ownerType); slotName = normalizeSlot(slotName);
        assertCanBind(ownerType, ownerId);
        String contentType = Optional.ofNullable(file.getContentType()).orElse("");
        String original = Optional.ofNullable(file.getOriginalFilename()).orElse("upload.bin");
        return store(file.getInputStream(), file.getSize(), contentType, original, altText, caption, slotName, ownerType, ownerId, null, null);
    }
    MediaAsset saveSeedAsset(Path source, String originalName, String contentType, String altText, String caption, String slotName, String ownerType, Long ownerId, Integer sortOrder, Boolean cover) throws IOException {
        ownerType = normalize(ownerType); slotName = normalizeSlot(slotName);
        assertOwnerExists(ownerType, ownerId);
        if (!Files.isRegularFile(source)) throw new IllegalArgumentException("Demo media file is missing: " + source);
        String type = Optional.ofNullable(contentType).filter(s -> !s.isBlank()).orElseGet(() -> probeContentType(source));
        try (InputStream in = Files.newInputStream(source)) {
            return store(in, Files.size(source), type, Optional.ofNullable(originalName).orElse(source.getFileName().toString()), altText, caption, slotName, ownerType, ownerId, sortOrder, cover);
        }
    }
    private MediaAsset store(InputStream input, long size, String contentType, String original, String altText, String caption, String slotName, String ownerType, Long ownerId, Integer sortOrder, Boolean cover) throws IOException {
        if (size <= 0 || size > maxBytes) throw new IllegalArgumentException("Invalid file size");
        if (!List.of("image/jpeg", "image/png", "image/webp", "image/gif", "application/pdf").contains(contentType)) throw new IllegalArgumentException("Unsupported file type");
        String safeOriginal = Path.of(original).getFileName().toString().replaceAll("[^A-Za-z0-9._-]", "-");
        String lower = safeOriginal.toLowerCase(Locale.ROOT);
        if (!(lower.endsWith(".png") || lower.endsWith(".jpg") || lower.endsWith(".jpeg") || lower.endsWith(".gif") || lower.endsWith(".webp") || lower.endsWith(".pdf"))) {
            throw new IllegalArgumentException("Unsupported file extension");
        }
        if (!extensionMatches(contentType, lower)) throw new IllegalArgumentException("File extension does not match content type");
        if (isSingleSlot(ownerType, slotName) && ownerId != null) deleteForOwnerSlot(ownerType, ownerId, slotName);
        String name = UUID.randomUUID() + "-" + safeOriginal;
        Path target = root.resolve(name).normalize();
        if (!target.startsWith(root.normalize())) throw new IllegalArgumentException("Invalid file path");
        Files.copy(input, target, StandardCopyOption.REPLACE_EXISTING);
        MediaAsset asset = new MediaAsset();
        asset.fileName = name; asset.originalName = safeOriginal; asset.storagePath = name; asset.publicUrl = this.baseUrl + "/uploads/" + name;
        asset.mimeType = contentType; asset.fileSize = size; asset.altText = altText; asset.caption = caption; asset.slotName = slotName; asset.ownerType = ownerType; asset.ownerId = ownerId; asset.sortOrder = sortOrder == null ? 0 : sortOrder; asset.cover = cover == null ? isSingleSlot(ownerType, slotName) : cover;
        return media.save(asset);
    }
    MediaAsset update(Long id, MediaAssetUpdateRequest req) {
        MediaAsset asset = media.findById(id).orElseThrow();
        assertCanManageAsset(asset);
        String nextOwnerType = req.ownerType() != null ? normalize(req.ownerType()) : asset.ownerType;
        Long nextOwnerId = req.ownerId() != null ? req.ownerId() : asset.ownerId;
        String nextSlot = req.slotName() != null ? normalizeSlot(req.slotName()) : asset.slotName;
        if (!Objects.equals(nextOwnerType, asset.ownerType) || !Objects.equals(nextOwnerId, asset.ownerId) || !Objects.equals(nextSlot, asset.slotName)) assertCanBind(nextOwnerType, nextOwnerId);
        if (req.altText() != null) asset.altText = req.altText();
        if (req.caption() != null) asset.caption = req.caption();
        if (req.sortOrder() != null) asset.sortOrder = req.sortOrder();
        if (req.ownerType() != null) asset.ownerType = nextOwnerType;
        if (req.ownerId() != null) asset.ownerId = req.ownerId();
        if (req.slotName() != null) asset.slotName = nextSlot;
        if (req.cover() != null) {
            if (req.cover() && asset.ownerType != null && asset.ownerId != null) {
                media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(asset.ownerType, asset.ownerId, asset.slotName).forEach(other -> {
                    if (!Objects.equals(other.id, asset.id)) { other.cover = false; media.save(other); }
                });
            }
            asset.cover = req.cover();
        }
        return media.save(asset);
    }
    void delete(Long id) throws IOException {
        MediaAsset asset = media.findById(id).orElseThrow();
        assertCanManageAsset(asset);
        deleteAsset(asset);
    }
    Page<MediaAsset> list(String ownerType, Long ownerId, String slotName, Pageable pageable) {
        ownerType = normalize(ownerType); slotName = normalizeOptionalSlot(slotName);
        boolean canUseLibrary = Current.user().permissions.contains("MEDIA_MANAGE");
        if (ownerType == null && !canUseLibrary) throw new AccessDeniedException("Media library access is required");
        if (ownerType != null && !canUseLibrary) assertCanBind(ownerType, ownerId);
        if (ownerType != null && ownerId != null && slotName != null) return media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(ownerType, ownerId, slotName, pageable);
        if (ownerType != null && ownerId != null) return media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(ownerType, ownerId, pageable);
        if (ownerType != null && slotName != null) return media.findByOwnerTypeAndSlotNameOrderByOwnerIdAscSortOrderAsc(ownerType, slotName, pageable);
        if (ownerType != null) return media.findByOwnerTypeOrderByOwnerIdAscSlotNameAscSortOrderAsc(ownerType, pageable);
        if (slotName != null) return media.findBySlotNameOrderByOwnerTypeAscOwnerIdAscSortOrderAsc(slotName, pageable);
        return media.findAll(pageable);
    }
    List<MediaAsset> publicList(String ownerType, Long ownerId, String slotName) {
        ownerType = normalize(ownerType); slotName = normalizeOptionalSlot(slotName);
        if (!Set.of("RESOURCE", "BANNER", "ANNOUNCEMENT", "FORUM_POST", "REVIEW").contains(ownerType) || ownerId == null) throw new AccessDeniedException("Media is not public");
        if (slotName != null) return media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(ownerType, ownerId, slotName);
        return media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(ownerType, ownerId);
    }
    List<MediaAsset> listOwned(String ownerType, Long ownerId, String slotName) {
        ownerType = normalize(ownerType); slotName = normalizeOptionalSlot(slotName); assertCanBind(ownerType, ownerId);
        if (slotName != null) return media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(ownerType, ownerId, slotName);
        return media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(ownerType, ownerId);
    }
    void deleteForOwner(String ownerType, Long ownerId) throws IOException {
        for (MediaAsset asset : media.findByOwnerTypeAndOwnerIdOrderBySlotNameAscSortOrderAsc(normalize(ownerType), ownerId)) deleteAsset(asset);
    }
    void deleteForOwnerSlot(String ownerType, Long ownerId, String slotName) throws IOException {
        for (MediaAsset asset : media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(normalize(ownerType), ownerId, normalizeSlot(slotName))) deleteAsset(asset);
    }
    private void deleteAsset(MediaAsset asset) throws IOException {
        Path resolved = root.resolve(asset.storagePath).normalize();
        if (resolved.startsWith(root.normalize()) && media.findAll().stream().filter(m -> !Objects.equals(m.id, asset.id)).noneMatch(m -> Objects.equals(m.storagePath, asset.storagePath))) Files.deleteIfExists(resolved);
        media.delete(asset);
    }
    private String normalize(String value) { return value == null || value.isBlank() ? null : value.trim().toUpperCase(Locale.ROOT); }
    private String normalizeSlot(String value) { return value == null || value.isBlank() ? "GENERAL" : value.trim().toUpperCase(Locale.ROOT); }
    private String normalizeOptionalSlot(String value) { return value == null || value.isBlank() ? null : value.trim().toUpperCase(Locale.ROOT); }
    private boolean has(String permission) { return Current.user().permissions.stream().anyMatch(permission::equals); }
    private boolean isSingleSlot(String ownerType, String slotName) {
        return Set.of("COVER", "IMAGE", "AVATAR").contains(slotName) && Set.of("RESOURCE", "BANNER", "ANNOUNCEMENT", "USER").contains(ownerType);
    }
    private boolean extensionMatches(String contentType, String lower) {
        if (contentType.equals("image/jpeg")) return lower.endsWith(".jpg") || lower.endsWith(".jpeg");
        if (contentType.equals("image/png")) return lower.endsWith(".png");
        if (contentType.equals("image/webp")) return lower.endsWith(".webp");
        if (contentType.equals("image/gif")) return lower.endsWith(".gif");
        return contentType.equals("application/pdf") && lower.endsWith(".pdf");
    }
    private String probeContentType(Path source) {
        try {
            String type = Files.probeContentType(source);
            if (type != null) return type;
        } catch (IOException ignored) {
        }
        String lower = source.getFileName().toString().toLowerCase(Locale.ROOT);
        if (lower.endsWith(".jpg") || lower.endsWith(".jpeg")) return "image/jpeg";
        if (lower.endsWith(".png")) return "image/png";
        if (lower.endsWith(".webp")) return "image/webp";
        if (lower.endsWith(".gif")) return "image/gif";
        if (lower.endsWith(".pdf")) return "application/pdf";
        return "application/octet-stream";
    }
    private void assertCanManageAsset(MediaAsset asset) { if (has("MEDIA_MANAGE")) return; assertCanBind(asset.ownerType, asset.ownerId); }
    private void assertOwnerExists(String ownerType, Long ownerId) {
        if (ownerType == null || ownerId == null) return;
        switch (ownerType) {
            case "RESOURCE" -> resources.findById(ownerId).orElseThrow();
            case "BANNER" -> banners.findById(ownerId).orElseThrow();
            case "ANNOUNCEMENT" -> announcements.findById(ownerId).orElseThrow();
            case "FORUM_POST" -> posts.findById(ownerId).orElseThrow();
            case "FEEDBACK" -> feedback.findById(ownerId).orElseThrow();
            case "REVIEW" -> reviews.findById(ownerId).orElseThrow();
            case "TASK" -> tasks.findById(ownerId).orElseThrow();
            case "USER" -> users.findById(ownerId).orElseThrow();
            default -> { }
        }
    }
    private void assertCanBind(String ownerType, Long ownerId) {
        if (ownerType == null) {
            if (!has("MEDIA_MANAGE")) throw new AccessDeniedException("Media library access is required");
            return;
        }
        switch (ownerType) {
            case "RESOURCE" -> { if (!has("RESOURCE_MANAGE")) throw new AccessDeniedException("Resource media requires RESOURCE_MANAGE"); resources.findById(ownerId).orElseThrow(); }
            case "BANNER" -> { if (!has("BANNER_MANAGE")) throw new AccessDeniedException("Banner media requires BANNER_MANAGE"); banners.findById(ownerId).orElseThrow(); }
            case "ANNOUNCEMENT" -> { if (!has("ANNOUNCEMENT_MANAGE")) throw new AccessDeniedException("Announcement media requires ANNOUNCEMENT_MANAGE"); announcements.findById(ownerId).orElseThrow(); }
            case "FORUM_POST" -> {
                ForumPost p = posts.findById(ownerId).orElseThrow();
                if (!has("FORUM_MODERATE") && (!has("FORUM_POST") || !Objects.equals(p.author.id, Current.user().id))) throw new AccessDeniedException("Forum media must belong to your post");
            }
            case "FEEDBACK" -> {
                Feedback f = feedback.findById(ownerId).orElseThrow();
                if (!has("FEEDBACK_MANAGE") && (!has("FEEDBACK_CREATE") || !Objects.equals(f.user.id, Current.user().id))) throw new AccessDeniedException("Feedback media must belong to your request");
            }
            case "REVIEW" -> {
                Review r = reviews.findById(ownerId).orElseThrow();
                if (!has("REVIEW_MODERATE") && (!has("REVIEW_CREATE_OWN") || !Objects.equals(r.owner.id, Current.user().id))) throw new AccessDeniedException("Review media must belong to your review");
            }
            case "TASK" -> {
                Task t = tasks.findById(ownerId).orElseThrow();
                if (!has("TASK_MANAGE") && (t.assignee == null || !Objects.equals(t.assignee.id, Current.user().id))) throw new AccessDeniedException("Task media must belong to an assigned task");
            }
            case "USER" -> {
                users.findById(ownerId).orElseThrow();
                if (!has("USER_MANAGE") && !Objects.equals(ownerId, Current.user().id)) throw new AccessDeniedException("Avatar media must belong to your account");
            }
            default -> { if (!has("MEDIA_MANAGE")) throw new AccessDeniedException("Unknown media owner type requires MEDIA_MANAGE"); }
        }
    }
}
