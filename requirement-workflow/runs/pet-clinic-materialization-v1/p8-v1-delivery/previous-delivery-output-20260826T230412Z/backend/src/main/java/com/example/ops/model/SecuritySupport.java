package com.example.ops.model;

import io.jsonwebtoken.*;
import io.jsonwebtoken.security.Keys;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.http.HttpMethod;
import org.springframework.security.authentication.*;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.*;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.*;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.*;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.stereotype.*;
import org.springframework.web.cors.*;
import org.springframework.web.filter.OncePerRequestFilter;

import javax.crypto.SecretKey;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;

@Configuration
@EnableMethodSecurity
class SecurityConfig {
    @Bean PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(); }

    @Bean SecurityFilterChain filterChain(HttpSecurity http, JwtFilter jwtFilter, ModuleToggleFilter moduleToggleFilter, @Value("${app.cors-allowed-origins}") String origins) throws Exception {
        CorsConfiguration cors = new CorsConfiguration();
        cors.setAllowedOrigins(Arrays.stream(origins.split(",")).map(String::trim).toList());
        cors.setAllowedMethods(List.of("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"));
        cors.setAllowedHeaders(List.of("*"));
        cors.setAllowCredentials(true);
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/**", cors);
        http.csrf(csrf -> csrf.disable())
                .cors(c -> c.configurationSource(source))
                .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .exceptionHandling(ex -> ex
                        .authenticationEntryPoint((req, res, authEx) -> res.sendError(HttpServletResponse.SC_UNAUTHORIZED))
                        .accessDeniedHandler((req, res, accessDeniedEx) -> res.sendError(HttpServletResponse.SC_FORBIDDEN)))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/actuator/health", "/v3/api-docs/**", "/swagger-ui/**", "/swagger-ui.html", "/uploads/**").permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/public/**").permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/forum/posts", "/api/forum/posts/*/comments").permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/reviews/public").permitAll()
                        .requestMatchers("/api/auth/login", "/api/auth/register", "/api/config").permitAll()
                        .anyRequest().authenticated())
                .addFilterBefore(moduleToggleFilter, UsernamePasswordAuthenticationFilter.class)
                .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }
}

@Service
class TemplateUserDetailsService implements UserDetailsService {
    private final UserRepo users;
    TemplateUserDetailsService(UserRepo users) { this.users = users; }
    public UserDetails loadUserByUsername(String username) {
        User user = users.findByUsername(username).orElseThrow(() -> new UsernameNotFoundException(username));
        return new TemplatePrincipal(user);
    }
}

class TemplatePrincipal implements UserDetails {
    final Long id; final String username; final String password; final boolean enabled; final Set<String> permissions;
    TemplatePrincipal(User user) {
        id = user.id; username = user.username; password = user.passwordHash; enabled = user.enabled;
        permissions = new LinkedHashSet<>();
        user.roles.forEach(r -> {
            permissions.add("ROLE_" + r.code);
            r.permissions.forEach(p -> permissions.add(p.code));
        });
    }
    public Collection<? extends GrantedAuthority> getAuthorities() { return permissions.stream().map(SimpleGrantedAuthority::new).toList(); }
    public String getPassword() { return password; }
    public String getUsername() { return username; }
    public boolean isAccountNonExpired() { return true; }
    public boolean isAccountNonLocked() { return true; }
    public boolean isCredentialsNonExpired() { return true; }
    public boolean isEnabled() { return enabled; }
}

@Service
class JwtService {
    private final SecretKey key; private final long expirationMinutes;
    JwtService(@Value("${app.jwt-secret}") String secret, @Value("${app.jwt-expiration-minutes}") long expirationMinutes) {
        this.key = Keys.hmacShaKeyFor(secret.getBytes(StandardCharsets.UTF_8));
        this.expirationMinutes = expirationMinutes;
    }
    String issue(TemplatePrincipal principal) {
        return Jwts.builder().subject(principal.username).claim("uid", principal.id)
                .issuedAt(Date.from(Instant.now()))
                .expiration(Date.from(Instant.now().plusSeconds(expirationMinutes * 60)))
                .signWith(key).compact();
    }
    String subject(String token) {
        return Jwts.parser().verifyWith(key).build().parseSignedClaims(token).getPayload().getSubject();
    }
}

@Component
class JwtFilter extends OncePerRequestFilter {
    private final JwtService jwt; private final TemplateUserDetailsService users; private final ModuleConfigService modules;
    JwtFilter(JwtService jwt, TemplateUserDetailsService users, ModuleConfigService modules) { this.jwt = jwt; this.users = users; this.modules = modules; }
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        if (req.getRequestURI().startsWith("/api/") && modules.disabledForPath(req.getRequestURI())) {
            res.setStatus(HttpServletResponse.SC_NOT_FOUND);
            res.getWriter().write("Module disabled");
            return;
        }
        String header = req.getHeader("Authorization");
        if (header != null && header.startsWith("Bearer ")) {
            try {
                UserDetails details = users.loadUserByUsername(jwt.subject(header.substring(7)));
                SecurityContextHolder.getContext().setAuthentication(new UsernamePasswordAuthenticationToken(details, null, details.getAuthorities()));
            } catch (JwtException | IllegalArgumentException ignored) { }
        }
        chain.doFilter(req, res);
    }
}

class Current {
    static TemplatePrincipal user() { return (TemplatePrincipal) SecurityContextHolder.getContext().getAuthentication().getPrincipal(); }
}
