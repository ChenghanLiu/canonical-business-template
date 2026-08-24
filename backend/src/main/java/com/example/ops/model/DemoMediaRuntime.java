package com.example.ops.model;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.yaml.snakeyaml.Yaml;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.*;
import java.util.*;

@Service
class DemoMediaSeeder implements ApplicationRunner {
    private static final Logger log = LoggerFactory.getLogger(DemoMediaSeeder.class);
    private static final String SEED_MARKER = "seed:demo-media:";

    private final boolean enabled;
    private final Path manifestPath;
    private final Path assetsRoot;
    private final UploadService upload;
    private final MediaAssetRepo media;
    private final ResourceRepo resources;
    private final BannerRepo banners;
    private final AnnouncementRepo announcements;
    private final UserRepo users;
    private final ModuleConfigService modules;

    DemoMediaSeeder(@Value("${app.demo-media-enabled:true}") boolean enabled,
                    @Value("${app.demo-media-manifest:../config/demo-media.yaml}") String manifestPath,
                    @Value("${app.demo-assets-dir:..}") String assetsRoot,
                    UploadService upload,
                    MediaAssetRepo media,
                    ResourceRepo resources,
                    BannerRepo banners,
                    AnnouncementRepo announcements,
                    UserRepo users,
                    ModuleConfigService modules) {
        this.enabled = enabled;
        this.manifestPath = Paths.get(manifestPath);
        this.assetsRoot = Paths.get(assetsRoot);
        this.upload = upload;
        this.media = media;
        this.resources = resources;
        this.banners = banners;
        this.announcements = announcements;
        this.users = users;
        this.modules = modules;
    }

    @Override
    public void run(ApplicationArguments args) throws Exception {
        if (!enabled) return;
        DemoMediaSeedReport report = seedFrom(manifestPath, assetsRoot);
        log.info("Demo media seed complete: imported={}, skipped={}, unresolved={}", report.imported(), report.skipped(), report.unresolved());
    }

    @Transactional
    DemoMediaSeedReport seedFrom(Path manifest, Path root) throws IOException {
        if (!Files.isRegularFile(manifest)) throw new IllegalStateException("Demo media manifest not found: " + manifest.toAbsolutePath());
        Map<String, Object> doc;
        try (InputStream in = Files.newInputStream(manifest)) {
            Object parsed = new Yaml().load(in);
            doc = asMap(parsed);
        }
        int generated = intValue(doc.get("generatedSyntheticCount"), 0);
        if (generated != 0) throw new IllegalStateException("Demo media manifest must not contain generated/synthetic assets");
        List<Map<String, Object>> assets = asMapList(doc.get("assets"));
        int imported = 0;
        int skipped = 0;
        int unresolved = 0;
        List<String> messages = new ArrayList<>();
        for (Map<String, Object> item : assets) {
            DemoMediaItem asset = DemoMediaItem.from(item);
            if (!moduleEnabled(asset.entityType())) {
                skipped++;
                messages.add("SKIP module disabled: " + asset.assetKey());
                continue;
            }
            Optional<Long> ownerId = resolveOwnerId(asset);
            if (ownerId.isEmpty()) {
                unresolved++;
                messages.add("UNRESOLVED owner: " + asset.assetKey() + " " + asset.entityType() + "/" + asset.entityKey());
                continue;
            }
            if (shouldSkipExisting(asset, ownerId.get())) {
                skipped++;
                messages.add("SKIP existing binding: " + asset.assetKey());
                continue;
            }
            Path source = resolveSource(root, asset.file());
            String caption = withSeedMarker(asset.caption(), asset.assetKey());
            upload.saveSeedAsset(source, source.getFileName().toString(), null, asset.altText(), caption, asset.slotName(), asset.entityType(), ownerId.get(), asset.sortOrder(), asset.cover());
            imported++;
            messages.add("IMPORT " + asset.assetKey());
        }
        return new DemoMediaSeedReport(imported, skipped, unresolved, messages);
    }

    private boolean shouldSkipExisting(DemoMediaItem asset, Long ownerId) {
        List<MediaAsset> existing = media.findByOwnerTypeAndOwnerIdAndSlotNameOrderBySortOrderAsc(asset.entityType(), ownerId, asset.slotName());
        if (isSingleSlot(asset.entityType(), asset.slotName()) && !existing.isEmpty()) return true;
        String originalName = Path.of(asset.file()).getFileName().toString();
        return existing.stream().anyMatch(m -> containsSeedMarker(m, asset.assetKey()) || originalName.equals(m.originalName));
    }

    private boolean containsSeedMarker(MediaAsset asset, String assetKey) {
        return Optional.ofNullable(asset.caption).orElse("").contains(SEED_MARKER + assetKey);
    }

    private String withSeedMarker(String caption, String assetKey) {
        String base = Optional.ofNullable(caption).orElse("").trim();
        String marker = SEED_MARKER + assetKey;
        if (base.contains(marker)) return base;
        return base.isBlank() ? marker : base + " [" + marker + "]";
    }

    private Path resolveSource(Path root, String file) {
        Path normalizedRoot = root.toAbsolutePath().normalize();
        Path resolved = normalizedRoot.resolve(file).normalize();
        if (!resolved.startsWith(normalizedRoot)) throw new IllegalArgumentException("Demo media file escapes asset root: " + file);
        if (!Files.isRegularFile(resolved)) throw new IllegalArgumentException("Demo media file is missing: " + resolved);
        return resolved;
    }

    private Optional<Long> resolveOwnerId(DemoMediaItem asset) {
        String lookup = Optional.ofNullable(asset.lookupName()).filter(s -> !s.isBlank()).orElse(asset.entityKey());
        String lookupKey = key(lookup);
        String entityKey = key(asset.entityKey());
        return switch (asset.entityType()) {
            case "RESOURCE" -> resources.findAll().stream()
                    .filter(r -> matches(r.name, lookup, lookupKey, entityKey))
                    .map(r -> r.id).findFirst();
            case "BANNER" -> banners.findAll().stream()
                    .filter(b -> matches(b.title, lookup, lookupKey, entityKey))
                    .map(b -> b.id).findFirst();
            case "ANNOUNCEMENT" -> announcements.findAll().stream()
                    .filter(a -> matches(a.title, lookup, lookupKey, entityKey))
                    .map(a -> a.id).findFirst();
            case "USER" -> users.findAll().stream()
                    .filter(u -> matches(u.username, lookup, lookupKey, entityKey))
                    .map(u -> u.id).findFirst();
            default -> Optional.empty();
        };
    }

    private boolean matches(String value, String lookup, String lookupKey, String entityKey) {
        if (value == null) return false;
        return value.equalsIgnoreCase(lookup) || key(value).equals(lookupKey) || key(value).equals(entityKey);
    }

    private boolean moduleEnabled(String ownerType) {
        return switch (ownerType) {
            case "RESOURCE" -> modules.enabled("catalog") && modules.enabled("media");
            case "BANNER", "ANNOUNCEMENT" -> modules.enabled("content") && modules.enabled("media");
            case "FORUM_POST" -> modules.enabled("forum") && modules.enabled("media");
            case "REVIEW" -> modules.enabled("review") && modules.enabled("media");
            case "TASK" -> modules.enabled("task") && modules.enabled("media");
            case "FEEDBACK" -> modules.enabled("feedback") && modules.enabled("media");
            case "USER" -> modules.enabled("identity") && modules.enabled("media");
            default -> modules.enabled("media");
        };
    }

    private boolean isSingleSlot(String ownerType, String slotName) {
        return Set.of("COVER", "IMAGE", "AVATAR").contains(slotName) && Set.of("RESOURCE", "BANNER", "ANNOUNCEMENT", "USER").contains(ownerType);
    }

    private String key(String value) {
        return Optional.ofNullable(value).orElse("")
                .trim()
                .toLowerCase(Locale.ROOT)
                .replaceAll("[^a-z0-9]+", "-")
                .replaceAll("(^-|-$)", "");
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> asMap(Object value) {
        if (value instanceof Map<?, ?> map) return (Map<String, Object>) map;
        throw new IllegalArgumentException("Expected YAML map");
    }

    @SuppressWarnings("unchecked")
    private List<Map<String, Object>> asMapList(Object value) {
        if (!(value instanceof List<?> list)) return List.of();
        List<Map<String, Object>> maps = new ArrayList<>();
        for (Object item : list) maps.add((Map<String, Object>) item);
        return maps;
    }

    private int intValue(Object value, int fallback) {
        if (value instanceof Number n) return n.intValue();
        if (value instanceof String s && !s.isBlank()) return Integer.parseInt(s);
        return fallback;
    }
}

record DemoMediaSeedReport(int imported, int skipped, int unresolved, List<String> messages) { }

record DemoMediaItem(String assetKey, String entityType, String entityKey, String lookupName, String slotName, String file, String altText, String caption, int sortOrder, boolean cover) {
    static DemoMediaItem from(Map<String, Object> item) {
        return new DemoMediaItem(
                required(item, "assetKey"),
                required(item, "entityType").toUpperCase(Locale.ROOT),
                required(item, "entityKey"),
                string(item.get("lookupName")),
                required(item, "slotName").toUpperCase(Locale.ROOT),
                required(item, "file"),
                string(item.get("altText")),
                string(item.get("caption")),
                intValue(item.get("sortOrder"), 0),
                boolValue(item.get("cover"), false)
        );
    }

    private static String required(Map<String, Object> item, String key) {
        String value = string(item.get(key));
        if (value == null || value.isBlank()) throw new IllegalArgumentException("Missing demo media field: " + key);
        return value;
    }

    private static String string(Object value) {
        return value == null ? null : String.valueOf(value);
    }

    private static int intValue(Object value, int fallback) {
        if (value instanceof Number n) return n.intValue();
        if (value instanceof String s && !s.isBlank()) return Integer.parseInt(s);
        return fallback;
    }

    private static boolean boolValue(Object value, boolean fallback) {
        if (value instanceof Boolean b) return b;
        if (value instanceof String s && !s.isBlank()) return Boolean.parseBoolean(s);
        return fallback;
    }
}
