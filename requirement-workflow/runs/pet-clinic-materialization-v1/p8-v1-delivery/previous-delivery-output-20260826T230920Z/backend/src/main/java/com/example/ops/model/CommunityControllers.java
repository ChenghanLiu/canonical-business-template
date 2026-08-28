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

@RestController @RequestMapping("/api/forum")
class ForumController {
    private final OperationsService ops; private final ForumPostRepo posts; private final ForumCommentRepo comments; private final ForumLikeRepo likes;
    ForumController(OperationsService ops, ForumPostRepo posts, ForumCommentRepo comments, ForumLikeRepo likes) { this.ops = ops; this.posts = posts; this.comments = comments; this.likes = likes; }
    @GetMapping("/posts") ApiResponse<Page<ForumPost>> posts(Pageable pageable) { return ApiResponse.ok(posts.findByDeletedFalse(pageable)); }
    @PostMapping("/posts") @PreAuthorize("hasAuthority('FORUM_POST')") ApiResponse<ForumPost> post(@RequestBody ForumPostRequest req) { return ApiResponse.ok(ops.createForumPost(req)); }
    @GetMapping("/posts/mine") @PreAuthorize("hasAuthority('FORUM_POST')") ApiResponse<Page<ForumPost>> mine(Pageable pageable) { return ApiResponse.ok(posts.findByAuthorIdAndDeletedFalse(Current.user().id, pageable)); }
    @GetMapping("/posts/{id}/comments") ApiResponse<List<ForumComment>> comments(@PathVariable Long id) { return ApiResponse.ok(comments.findByPostIdAndDeletedFalseOrderByCreatedAtAsc(id)); }
    @PostMapping("/posts/{id}/comments") @PreAuthorize("hasAuthority('FORUM_POST')") ApiResponse<ForumComment> comment(@PathVariable Long id, @RequestBody CommentRequest req) { ForumComment c = new ForumComment(); c.post = posts.findById(id).orElseThrow(); c.author = ops.me(); c.content = req.content(); if (req.parentId() != null) c.parent = comments.findById(req.parentId()).orElseThrow(); return ApiResponse.ok(comments.save(c)); }
    @PostMapping("/posts/{id}/like") @PreAuthorize("hasAuthority('FORUM_POST')") ApiResponse<Map<String, Long>> like(@PathVariable Long id) { likes.findByPostIdAndUserId(id, Current.user().id).ifPresentOrElse(likes::delete, () -> { ForumLike l = new ForumLike(); l.post = posts.findById(id).orElseThrow(); l.user = ops.me(); likes.save(l); }); return ApiResponse.ok(Map.of("likes", likes.countByPostId(id))); }
    @DeleteMapping("/posts/{id}") @PreAuthorize("hasAuthority('FORUM_MODERATE')") ApiResponse<Void> delete(@PathVariable Long id) throws Exception { ops.deleteForumPost(id); return ApiResponse.ok(null); }
}

@RestController @RequestMapping("/api/feedback")
class FeedbackController {
    private final OperationsService ops; private final FeedbackRepo feedback;
    FeedbackController(OperationsService ops, FeedbackRepo feedback) { this.ops = ops; this.feedback = feedback; }
    @PostMapping @PreAuthorize("hasAuthority('FEEDBACK_CREATE')") ApiResponse<Feedback> create(@RequestBody FeedbackRequest req) { return ApiResponse.ok(ops.createFeedback(req)); }
    @GetMapping("/mine") @PreAuthorize("hasAuthority('FEEDBACK_CREATE')") ApiResponse<Page<Feedback>> mine(Pageable pageable) { return ApiResponse.ok(feedback.findByUserId(Current.user().id, pageable)); }
    @GetMapping @PreAuthorize("hasAuthority('FEEDBACK_MANAGE')") ApiResponse<Page<Feedback>> all(Pageable pageable) { return ApiResponse.ok(feedback.findAll(pageable)); }
    @PostMapping("/{id}/reply") @PreAuthorize("hasAuthority('FEEDBACK_MANAGE')") ApiResponse<Feedback> reply(@PathVariable Long id, @RequestBody FeedbackReplyRequest req) { Feedback f = feedback.findById(id).orElseThrow(); f.status = req.status(); f.reply = req.reply(); return ApiResponse.ok(feedback.save(f)); }
}
