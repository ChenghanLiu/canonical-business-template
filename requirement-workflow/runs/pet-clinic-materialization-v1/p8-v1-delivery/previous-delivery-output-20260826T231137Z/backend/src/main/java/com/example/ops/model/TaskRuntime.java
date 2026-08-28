package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.*;

interface TaskLifecycleHook {
    default void onTaskCreated(Task task) {}
    default void onTaskStarted(Task task) {}
    default void onTaskCompleted(Task task) {}
    default void onIssueReported(Task task) {}
}

@Service
class NotificationTaskLifecycleHook implements TaskLifecycleHook {
    private final NotificationService notifications;
    NotificationTaskLifecycleHook(NotificationService notifications) { this.notifications = notifications; }
    @Override public void onTaskCreated(Task task) {
        if (task.assignee != null) notifications.create(task.assignee.id, "TASK", "Task assigned", task.title, "TASK", task.id);
    }
    @Override public void onIssueReported(Task task) {
        notifications.create(task.createdBy.id, "TASK_ISSUE", "Task issue reported", task.title, "TASK", task.id);
    }
}

@Service
class TaskService {
    private final TaskRepo tasks; private final TaskNoteRepo notes; private final UserRepo users; private final List<TaskLifecycleHook> hooks;
    TaskService(TaskRepo tasks, TaskNoteRepo notes, UserRepo users, List<TaskLifecycleHook> hooks) { this.tasks = tasks; this.notes = notes; this.users = users; this.hooks = hooks; }
    Page<Task> all(Enums.TaskStatus status, String type, Long assigneeId, Pageable pageable) { return tasks.search(status, RequestParams.blankToNull(type), assigneeId, pageable); }
    Page<Task> mine(Pageable pageable) { return tasks.findByAssigneeId(Current.user().id, pageable); }
    List<TaskNote> notes(Long taskId) { assertCanRead(tasks.findById(taskId).orElseThrow()); return notes.findByTaskIdOrderByCreatedAtAsc(taskId); }
    @Transactional Task create(TaskRequest req) {
        Task t = new Task();
        t.type = Optional.ofNullable(RequestParams.blankToNull(req.type())).orElse("GENERAL");
        t.title = Optional.ofNullable(RequestParams.blankToNull(req.title())).orElseThrow(() -> new IllegalArgumentException("Task title is required"));
        t.description = req.description();
        t.createdBy = users.findById(Current.user().id).orElseThrow();
        t.assignee = req.assigneeId() == null ? null : users.findById(req.assigneeId()).orElseThrow();
        t.relatedEntityType = req.relatedEntityType();
        t.relatedEntityId = req.relatedEntityId();
        t.priority = Optional.ofNullable(req.priority()).orElse(Enums.TaskPriority.NORMAL);
        t.scheduledAt = req.scheduledAt();
        t.dueAt = req.dueAt();
        t.note = req.note();
        Task saved = tasks.save(t);
        hooks.forEach(h -> h.onTaskCreated(saved));
        return saved;
    }
    @Transactional Task assign(Long id, TaskAssignRequest req) {
        Task t = tasks.findById(id).orElseThrow();
        t.assignee = users.findById(req.assigneeId()).orElseThrow();
        if (req.note() != null && !req.note().isBlank()) addNote(t.id, new TaskNoteRequest(req.note()));
        return t;
    }
    @Transactional Task start(Long id) {
        Task t = tasks.findById(id).orElseThrow(); assertAssignedOrManage(t, "TASK_START_ASSIGNED");
        if (t.status != Enums.TaskStatus.PENDING && t.status != Enums.TaskStatus.ISSUE_REPORTED) throw new IllegalArgumentException("Task cannot start from " + t.status);
        t.status = Enums.TaskStatus.IN_PROGRESS; t.startedAt = Instant.now(); hooks.forEach(h -> h.onTaskStarted(t)); return t;
    }
    @Transactional Task complete(Long id) {
        Task t = tasks.findById(id).orElseThrow(); assertAssignedOrManage(t, "TASK_COMPLETE_ASSIGNED");
        if (t.status != Enums.TaskStatus.IN_PROGRESS && t.status != Enums.TaskStatus.ISSUE_REPORTED) throw new IllegalArgumentException("Task cannot complete from " + t.status);
        t.status = Enums.TaskStatus.COMPLETED; t.completedAt = Instant.now(); hooks.forEach(h -> h.onTaskCompleted(t)); return t;
    }
    @Transactional Task reportIssue(Long id, TaskNoteRequest req) {
        Task t = tasks.findById(id).orElseThrow(); assertAssignedOrManage(t, "TASK_START_ASSIGNED");
        if (t.status == Enums.TaskStatus.COMPLETED || t.status == Enums.TaskStatus.CANCELLED) throw new IllegalArgumentException("Task is closed");
        t.status = Enums.TaskStatus.ISSUE_REPORTED; addNote(t.id, req); hooks.forEach(h -> h.onIssueReported(t)); return t;
    }
    @Transactional Task cancel(Long id, TaskNoteRequest req) {
        Task t = tasks.findById(id).orElseThrow();
        if (!Current.user().permissions.contains("TASK_CANCEL") && !Current.user().permissions.contains("TASK_MANAGE")) throw new AccessDeniedException("TASK_CANCEL required");
        if (t.status == Enums.TaskStatus.COMPLETED || t.status == Enums.TaskStatus.CANCELLED) throw new IllegalArgumentException("Task is closed");
        t.status = Enums.TaskStatus.CANCELLED; if (req != null && req.note() != null) addNote(t.id, req); return t;
    }
    @Transactional TaskNote addNote(Long id, TaskNoteRequest req) {
        Task t = tasks.findById(id).orElseThrow(); assertCanRead(t);
        TaskNote n = new TaskNote(); n.task = t; n.author = users.findById(Current.user().id).orElseThrow(); n.note = req.note(); return notes.save(n);
    }
    private void assertCanRead(Task t) {
        if (Current.user().permissions.contains("TASK_READ_ALL") || Current.user().permissions.contains("TASK_MANAGE")) return;
        if (t.assignee != null && Objects.equals(t.assignee.id, Current.user().id) && Current.user().permissions.contains("TASK_READ_ASSIGNED")) return;
        throw new AccessDeniedException("Task access denied");
    }
    private void assertAssignedOrManage(Task t, String permission) {
        if (Current.user().permissions.contains("TASK_MANAGE")) return;
        if (t.assignee != null && Objects.equals(t.assignee.id, Current.user().id) && Current.user().permissions.contains(permission)) return;
        throw new AccessDeniedException("Task action denied");
    }
}
