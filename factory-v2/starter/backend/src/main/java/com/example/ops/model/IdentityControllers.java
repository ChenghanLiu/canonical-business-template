package com.example.ops.model;

import com.example.ops.common.ApiResponse;
import jakarta.validation.Valid;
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
@RequestMapping("/api/auth")
class AuthController {
    private final AuthFacade auth;
    AuthController(AuthFacade auth) { this.auth = auth; }
    @PostMapping("/login") ApiResponse<LoginResponse> login(@Valid @RequestBody LoginRequest req) { return ApiResponse.ok(auth.login(req)); }
    @PostMapping("/register") ApiResponse<UserView> register(@Valid @RequestBody RegisterRequest req) { return ApiResponse.ok(auth.register(req)); }
    @GetMapping("/me") ApiResponse<UserView> me() { return ApiResponse.ok(UserView.of(auth.current())); }
    @PutMapping("/password") ApiResponse<Void> password(@Valid @RequestBody ChangePasswordRequest req) { auth.changePassword(req); return ApiResponse.ok(null); }
    @PostMapping("/logout") ApiResponse<Void> logout() { return ApiResponse.ok(null); }
}

@RestController @RequestMapping("/api/admin/users") @PreAuthorize("hasAuthority('USER_MANAGE')")
class AdminUserController {
    private final UserAdminService users; private final RoleRepo roles; private final PermissionRepo permissions;
    AdminUserController(UserAdminService users, RoleRepo roles, PermissionRepo permissions) { this.users = users; this.roles = roles; this.permissions = permissions; }
    @GetMapping ApiResponse<Page<UserView>> list(@RequestParam(required = false) String q, Pageable pageable) { return ApiResponse.ok(users.list(q, pageable)); }
    @PostMapping ApiResponse<UserView> create(@Valid @RequestBody RegisterRequest req) { return ApiResponse.ok(users.create(req)); }
    @PutMapping("/{id}") ApiResponse<UserView> update(@PathVariable Long id, @RequestBody UserUpdateRequest req) { return ApiResponse.ok(users.update(id, req)); }
    @GetMapping("/roles") ApiResponse<List<Role>> roles() { return ApiResponse.ok(roles.findAll()); }
    @GetMapping("/permissions") ApiResponse<List<Permission>> permissions() { return ApiResponse.ok(permissions.findAll()); }
}
