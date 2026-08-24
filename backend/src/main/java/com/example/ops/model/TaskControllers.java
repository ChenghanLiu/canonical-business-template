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

@RestController @RequestMapping("/api/tasks")
class TaskController {
    private final TaskService tasks;
    TaskController(TaskService tasks) { this.tasks = tasks; }
    @GetMapping @PreAuthorize("hasAnyAuthority('TASK_READ_ALL','TASK_MANAGE')") ApiResponse<Page<Task>> all(@RequestParam(required = false) Enums.TaskStatus status, @RequestParam(required = false) String type, @RequestParam(required = false) Long assigneeId, Pageable pageable) { return ApiResponse.ok(tasks.all(status, type, assigneeId, pageable)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('TASK_READ_ASSIGNED')") ApiResponse<Page<Task>> mine(Pageable pageable) { return ApiResponse.ok(tasks.mine(pageable)); }
    @PostMapping @PreAuthorize("hasAnyAuthority('TASK_CREATE','TASK_MANAGE')") ApiResponse<Task> create(@RequestBody TaskRequest req) { return ApiResponse.ok(tasks.create(req)); }
    @PostMapping("/{id}/assign") @PreAuthorize("hasAnyAuthority('TASK_ASSIGN','TASK_MANAGE')") ApiResponse<Task> assign(@PathVariable Long id, @RequestBody TaskAssignRequest req) { return ApiResponse.ok(tasks.assign(id, req)); }
    @PostMapping("/{id}/start") @PreAuthorize("hasAnyAuthority('TASK_START_ASSIGNED','TASK_MANAGE')") ApiResponse<Task> start(@PathVariable Long id) { return ApiResponse.ok(tasks.start(id)); }
    @PostMapping("/{id}/complete") @PreAuthorize("hasAnyAuthority('TASK_COMPLETE_ASSIGNED','TASK_MANAGE')") ApiResponse<Task> complete(@PathVariable Long id) { return ApiResponse.ok(tasks.complete(id)); }
    @PostMapping("/{id}/issue") @PreAuthorize("hasAnyAuthority('TASK_START_ASSIGNED','TASK_MANAGE')") ApiResponse<Task> issue(@PathVariable Long id, @RequestBody TaskNoteRequest req) { return ApiResponse.ok(tasks.reportIssue(id, req)); }
    @PostMapping("/{id}/cancel") @PreAuthorize("hasAnyAuthority('TASK_CANCEL','TASK_MANAGE')") ApiResponse<Task> cancel(@PathVariable Long id, @RequestBody(required = false) TaskNoteRequest req) { return ApiResponse.ok(tasks.cancel(id, req)); }
    @GetMapping("/{id}/notes") @PreAuthorize("hasAnyAuthority('TASK_READ_ASSIGNED','TASK_READ_ALL','TASK_MANAGE')") ApiResponse<List<TaskNote>> notes(@PathVariable Long id) { return ApiResponse.ok(tasks.notes(id)); }
    @PostMapping("/{id}/notes") @PreAuthorize("hasAnyAuthority('TASK_READ_ASSIGNED','TASK_READ_ALL','TASK_MANAGE')") ApiResponse<TaskNote> note(@PathVariable Long id, @RequestBody TaskNoteRequest req) { return ApiResponse.ok(tasks.addNote(id, req)); }
}
