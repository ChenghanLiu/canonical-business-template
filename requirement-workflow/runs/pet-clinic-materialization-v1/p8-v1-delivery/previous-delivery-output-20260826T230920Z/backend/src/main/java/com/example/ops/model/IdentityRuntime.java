package com.example.ops.model;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.*;
import org.springframework.security.authentication.*;
import org.springframework.security.config.annotation.authentication.builders.AuthenticationManagerBuilder;
import org.springframework.security.core.Authentication;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
class AuthFacade {
    private final UserRepo users; private final RoleRepo roles; private final PasswordEncoder encoder; private final AuthenticationManagerBuilder auth; private final JwtService jwt;
    @Value("${app.registration-enabled}") boolean registrationEnabled;
    AuthFacade(UserRepo users, RoleRepo roles, PasswordEncoder encoder, AuthenticationManagerBuilder auth, JwtService jwt) {
        this.users = users; this.roles = roles; this.encoder = encoder; this.auth = auth; this.jwt = jwt;
    }
    LoginResponse login(LoginRequest req) {
        Authentication a = auth.getObject().authenticate(new UsernamePasswordAuthenticationToken(req.username(), req.password()));
        TemplatePrincipal p = (TemplatePrincipal) a.getPrincipal();
        return new LoginResponse(jwt.issue(p), UserView.of(users.findByUsername(p.username).orElseThrow()));
    }
    @Transactional UserView register(RegisterRequest req) {
        if (!registrationEnabled) throw new IllegalArgumentException("Registration is disabled");
        if (users.existsByUsername(req.username()) || users.existsByEmail(req.email())) throw new IllegalArgumentException("Username or email already exists");
        User u = new User(); u.username = req.username(); u.email = req.email(); u.displayName = req.displayName(); u.passwordHash = encoder.encode(req.password());
        u.roles.add(roles.findByCode("USER").orElseThrow());
        return UserView.of(users.save(u));
    }
    User current() { return users.findById(Current.user().id).orElseThrow(); }
    @Transactional void changePassword(ChangePasswordRequest req) {
        User u = current();
        if (!encoder.matches(req.oldPassword(), u.passwordHash)) throw new IllegalArgumentException("Old password is incorrect");
        u.passwordHash = encoder.encode(req.newPassword());
    }
}

@Service
class UserAdminService {
    private final UserRepo users; private final RoleRepo roles; private final PasswordEncoder encoder;
    UserAdminService(UserRepo users, RoleRepo roles, PasswordEncoder encoder) { this.users = users; this.roles = roles; this.encoder = encoder; }
    Page<UserView> list(String q, Pageable pageable) {
        Page<User> page = (q == null || q.isBlank()) ? users.findAll(pageable) : users.search(q, pageable);
        return page.map(UserView::of);
    }
    @Transactional UserView create(RegisterRequest req) {
        User u = new User(); u.username = req.username(); u.email = req.email(); u.displayName = req.displayName(); u.passwordHash = encoder.encode(req.password());
        u.roles.add(roles.findByCode("USER").orElseThrow());
        return UserView.of(users.save(u));
    }
    @Transactional UserView update(Long id, UserUpdateRequest req) {
        User u = users.findById(id).orElseThrow();
        if (req.email() != null) u.email = req.email();
        if (req.displayName() != null) u.displayName = req.displayName();
        if (req.phone() != null) u.phone = req.phone();
        if (req.enabled() != null) u.enabled = req.enabled();
        if (req.roles() != null) {
            u.roles.clear();
            req.roles().forEach(code -> u.roles.add(roles.findByCode(code).orElseThrow()));
        }
        return UserView.of(u);
    }
}
