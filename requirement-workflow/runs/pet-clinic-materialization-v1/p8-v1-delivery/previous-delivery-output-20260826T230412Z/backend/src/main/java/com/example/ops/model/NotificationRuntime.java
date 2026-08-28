package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
class NotificationService {
    private final NotificationRepo notifications; private final UserRepo users;
    NotificationService(NotificationRepo notifications, UserRepo users) { this.notifications = notifications; this.users = users; }
    InAppNotification create(Long userId, String type, String title, String message, String relatedEntityType, Long relatedEntityId) {
        InAppNotification n = new InAppNotification();
        n.user = users.findById(userId).orElseThrow();
        n.type = Optional.ofNullable(type).orElse("INFO");
        n.title = title;
        n.message = message;
        n.relatedEntityType = relatedEntityType;
        n.relatedEntityId = relatedEntityId;
        return notifications.save(n);
    }
    InAppNotification create(NotificationRequest req) { return create(req.userId(), req.type(), req.title(), req.message(), req.relatedEntityType(), req.relatedEntityId()); }
    Page<InAppNotification> own(Pageable pageable) { return notifications.findByUserIdOrderByCreatedAtDesc(Current.user().id, pageable); }
    long unreadCount() { return notifications.countByUserIdAndReadFalse(Current.user().id); }
    @Transactional InAppNotification markRead(Long id) {
        InAppNotification n = notifications.findById(id).orElseThrow();
        if (!Objects.equals(n.user.id, Current.user().id)) throw new AccessDeniedException("Not your notification");
        n.read = true;
        return n;
    }
    @Transactional void markAllRead() { notifications.findByUserIdAndReadFalse(Current.user().id).forEach(n -> n.read = true); }
}
