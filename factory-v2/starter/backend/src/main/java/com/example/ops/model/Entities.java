package com.example.ops.model;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;
import java.time.Instant;
import java.util.*;

@MappedSuperclass
abstract class AuditedEntity {
    @Column(nullable = false, updatable = false) Instant createdAt = Instant.now();
    @Column(nullable = false) Instant updatedAt = Instant.now();
    @PrePersist void prePersist() { createdAt = Instant.now(); updatedAt = createdAt; }
    @PreUpdate void preUpdate() { updatedAt = Instant.now(); }
}

@Entity @Table(name = "users")
class User extends AuditedEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 80) public String username;
    @Column(nullable = false, unique = true, length = 160) public String email;
    @JsonIgnore @Column(nullable = false) public String passwordHash;
    @Column(nullable = false) public String displayName;
    @Column(nullable = false) public boolean enabled = true;
    public String phone;
    @ManyToMany(fetch = FetchType.EAGER)
    @JoinTable(name = "user_roles", joinColumns = @JoinColumn(name = "user_id"), inverseJoinColumns = @JoinColumn(name = "role_id"))
    public Set<Role> roles = new LinkedHashSet<>();
}

@Entity @Table(name = "roles")
class Role {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 80) public String code;
    @Column(nullable = false, length = 120) public String name;
    public String description;
    @ManyToMany(fetch = FetchType.EAGER)
    @JoinTable(name = "role_permissions", joinColumns = @JoinColumn(name = "role_id"), inverseJoinColumns = @JoinColumn(name = "permission_id"))
    public Set<Permission> permissions = new LinkedHashSet<>();
}

@Entity @Table(name = "permissions")
class Permission {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) public Long id;
    @Column(nullable = false, unique = true, length = 120) public String code;
    @Column(nullable = false) public String description;
}

