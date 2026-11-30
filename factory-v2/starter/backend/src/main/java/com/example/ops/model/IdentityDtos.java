package com.example.ops.model;
import java.util.*;
import jakarta.validation.constraints.*;
record LoginRequest(@NotBlank String username, @NotBlank String password) {}
record RegisterRequest(@NotBlank @Size(max=80) String username, @Email @NotBlank String email,
                       @NotBlank @Size(min=8, max=72) String password, @NotBlank String displayName) {}
record LoginResponse(String token, UserView user) {}
record UserView(Long id, String username, String email, String displayName, boolean enabled, Set<String> roles, Set<String> permissions) {
    static UserView of(User u) {
        Set<String> roles = new LinkedHashSet<>(); Set<String> perms = new LinkedHashSet<>();
        u.roles.forEach(r -> { roles.add(r.code); r.permissions.forEach(p -> perms.add(p.code)); });
        return new UserView(u.id, u.username, u.email, u.displayName, u.enabled, roles, perms);
    }
}
record UserUpdateRequest(String email, String displayName, String phone, Boolean enabled, Set<String> roles) {}
record ChangePasswordRequest(@NotBlank String oldPassword, @NotBlank @Size(min=8, max=72) String newPassword) {}
