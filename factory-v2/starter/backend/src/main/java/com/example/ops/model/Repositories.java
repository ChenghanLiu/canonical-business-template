package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.repository.query.Param;

import java.util.*;

interface UserRepo extends JpaRepository<User, Long> {
    Optional<User> findByUsername(String username);
    Optional<User> findByEmail(String email);
    boolean existsByUsername(String username);
    boolean existsByEmail(String email);
    @Query("select u from User u where lower(u.username) like lower(concat('%',:q,'%')) or lower(u.email) like lower(concat('%',:q,'%')) or lower(u.displayName) like lower(concat('%',:q,'%'))")
    Page<User> search(@Param("q") String q, Pageable pageable);
}
interface RoleRepo extends JpaRepository<Role, Long> { Optional<Role> findByCode(String code); }
interface PermissionRepo extends JpaRepository<Permission, Long> { Optional<Permission> findByCode(String code); }
