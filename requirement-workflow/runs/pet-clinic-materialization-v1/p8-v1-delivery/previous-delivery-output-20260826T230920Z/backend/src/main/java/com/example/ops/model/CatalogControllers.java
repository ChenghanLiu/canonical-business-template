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

@RestController @RequestMapping("/api/resources")
class ResourceController {
    private final OperationsService ops; private final ResourceRepo resources;
    ResourceController(OperationsService ops, ResourceRepo resources) { this.ops = ops; this.resources = resources; }
    @GetMapping @PreAuthorize("hasAuthority('RESOURCE_READ')") ApiResponse<Page<ManagedResource>> list(@RequestParam(required = false) String q, @RequestParam(required = false) String category, Pageable pageable) { return ApiResponse.ok(resources.search(RequestParams.blankToNull(q), RequestParams.blankToNull(category), pageable)); }
    @PostMapping @PreAuthorize("hasAuthority('RESOURCE_MANAGE')") ApiResponse<ManagedResource> create(@RequestBody ResourceRequest req) { return ApiResponse.ok(ops.saveResource(null, req)); }
    @PutMapping("/{id}") @PreAuthorize("hasAuthority('RESOURCE_MANAGE')") ApiResponse<ManagedResource> update(@PathVariable Long id, @RequestBody ResourceRequest req) { return ApiResponse.ok(ops.saveResource(id, req)); }
    @DeleteMapping("/{id}") @PreAuthorize("hasAuthority('RESOURCE_MANAGE')") ApiResponse<Void> delete(@PathVariable Long id) throws Exception { ops.deleteResource(id); return ApiResponse.ok(null); }
}

@RestController @RequestMapping("/api/categories")
class CategoryController {
    private final CategoryService categories;
    CategoryController(CategoryService categories) { this.categories = categories; }
    @GetMapping @PreAuthorize("hasAuthority('CATEGORY_READ') or hasAuthority('RESOURCE_READ')") ApiResponse<Page<Category>> list(Pageable pageable) { return ApiResponse.ok(categories.list(pageable)); }
    @GetMapping("/active") ApiResponse<List<Category>> active() { return ApiResponse.ok(categories.active()); }
    @PostMapping @PreAuthorize("hasAuthority('CATEGORY_MANAGE')") ApiResponse<Category> create(@RequestBody CategoryRequest req) { return ApiResponse.ok(categories.save(null, req)); }
    @PutMapping("/{id}") @PreAuthorize("hasAuthority('CATEGORY_MANAGE')") ApiResponse<Category> update(@PathVariable Long id, @RequestBody CategoryRequest req) { return ApiResponse.ok(categories.save(id, req)); }
    @DeleteMapping("/{id}") @PreAuthorize("hasAuthority('CATEGORY_MANAGE')") ApiResponse<Void> delete(@PathVariable Long id) { categories.delete(id); return ApiResponse.ok(null); }
}
