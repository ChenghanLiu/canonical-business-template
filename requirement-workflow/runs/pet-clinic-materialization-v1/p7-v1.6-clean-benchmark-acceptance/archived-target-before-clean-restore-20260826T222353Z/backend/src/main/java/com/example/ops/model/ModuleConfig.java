package com.example.ops.model;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Service;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerInterceptor;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.io.IOException;
import java.util.*;

@Service
class ModuleConfigService {
    private final Set<String> disabled;
    private final Map<String, String> pathModules = new LinkedHashMap<>();

    ModuleConfigService(@Value("${app.disabled-modules:}") String disabledModules) {
        this.disabled = new LinkedHashSet<>();
        Arrays.stream(Optional.ofNullable(disabledModules).orElse("").split(","))
                .map(String::trim).filter(s -> !s.isBlank())
                .map(s -> s.replace("-", "").replace("_", "").toLowerCase(Locale.ROOT))
                .forEach(this.disabled::add);
        register("/api/forum", "forum");
        register("/api/orders", "order");
        register("/api/canonical-orders", "order");
        register("/api/tasks", "task");
        register("/api/categories", "category");
        register("/api/catalog", "catalog");
        register("/api/resources", "catalog");
        register("/api/reservations", "reservation");
        register("/api/bookings", "reservation");
        register("/api/reviews", "review");
        register("/api/feedback", "feedback");
        register("/api/notifications", "notificationInApp");
        register("/api/wallet", "walletDemo");
        register("/api/content", "content");
        register("/api/media", "media");
        register("/api/admin/dashboard", "dashboard");
    }

    private void register(String prefix, String module) { pathModules.put(prefix, normalize(module)); }
    private String normalize(String value) { return value.replace("-", "").replace("_", "").toLowerCase(Locale.ROOT); }
    boolean enabled(String module) { return !disabled.contains(normalize(module)); }
    boolean disabledForPath(String path) {
        return pathModules.entrySet().stream().anyMatch(e -> path.startsWith(e.getKey()) && disabled.contains(e.getValue()));
    }
    Map<String, Boolean> modules() {
        Map<String, Boolean> modules = new LinkedHashMap<>();
        for (String module : List.of("identity","media","content","category","catalog","reservation","order","task","review","feedback","forum","walletDemo","notificationInApp","dashboard")) {
            modules.put(module, enabled(module));
        }
        return modules;
    }
}

@Service
class ModuleToggleInterceptor implements HandlerInterceptor {
    private final ModuleConfigService modules;
    ModuleToggleInterceptor(ModuleConfigService modules) { this.modules = modules; }
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {
        if (modules.disabledForPath(request.getRequestURI())) {
            response.setStatus(HttpServletResponse.SC_NOT_FOUND);
            response.getWriter().write("Module disabled");
            return false;
        }
        return true;
    }
}

@Service
@Order(Ordered.HIGHEST_PRECEDENCE)
class ModuleToggleFilter extends OncePerRequestFilter {
    private final ModuleConfigService modules;
    ModuleToggleFilter(ModuleConfigService modules) { this.modules = modules; }
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain) throws ServletException, IOException {
        if (request.getRequestURI().startsWith("/api/") && modules.disabledForPath(request.getRequestURI())) {
            response.setStatus(HttpServletResponse.SC_NOT_FOUND);
            response.getWriter().write("Module disabled");
            return;
        }
        chain.doFilter(request, response);
    }
}

@org.springframework.context.annotation.Configuration
class ModuleToggleWebConfig implements WebMvcConfigurer {
    private final ModuleToggleInterceptor interceptor;
    ModuleToggleWebConfig(ModuleToggleInterceptor interceptor) { this.interceptor = interceptor; }
    public void addInterceptors(InterceptorRegistry registry) { registry.addInterceptor(interceptor).addPathPatterns("/api/**"); }
}
