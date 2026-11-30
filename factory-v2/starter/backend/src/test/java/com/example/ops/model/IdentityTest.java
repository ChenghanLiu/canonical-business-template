package com.example.ops.model;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.web.servlet.MockMvc;
import com.fasterxml.jackson.databind.ObjectMapper;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties={"spring.datasource.url=jdbc:h2:mem:identity;MODE=MySQL", "spring.datasource.driver-class-name=org.h2.Driver",
    "spring.jpa.hibernate.ddl-auto=create-drop", "spring.flyway.enabled=false"})
@AutoConfigureMockMvc
class IdentityTest {
    @Autowired MockMvc mvc;
    @Autowired UserRepo users;
    @Autowired RoleRepo roles;
    @Autowired PasswordEncoder passwords;
    @Autowired ObjectMapper json;

    @BeforeEach void seed() {
        users.deleteAll(); roles.deleteAll();
        Role role = new Role(); role.code="USER"; role.name="User"; roles.save(role);
        User u=new User(); u.username="user"; u.displayName="Demo user"; u.email="user@example.test";
        u.passwordHash=passwords.encode("user123"); u.roles.add(role); users.save(u);
    }
    @Test void loginReadbackAndPermissions() throws Exception {
        var response=mvc.perform(post("/api/auth/login").contentType("application/json")
            .content("{\"username\":\"user\",\"password\":\"user123\"}"))
            .andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        String token=json.readTree(response).path("data").path("token").asText();
        mvc.perform(get("/api/auth/me").header("Authorization","Bearer "+token))
            .andExpect(status().isOk()).andExpect(jsonPath("$.data.username").value("user"));
        mvc.perform(get("/api/admin/users").header("Authorization","Bearer "+token)).andExpect(status().isForbidden());
        var u=users.findByUsername("user").orElseThrow(); u.enabled=false; users.save(u);
        mvc.perform(get("/api/auth/me").header("Authorization","Bearer "+token)).andExpect(status().isUnauthorized());
    }
    @Test void noPublicResetAndInvalidCredentials() throws Exception {
        mvc.perform(post("/api/reset")).andExpect(status().isUnauthorized());
        mvc.perform(post("/api/auth/login").contentType("application/json").content("{}"))
            .andExpect(status().isBadRequest());
        mvc.perform(post("/api/auth/login").contentType("application/json")
            .content("{\"username\":\"user\",\"password\":\"bad\"}"))
            .andExpect(status().isUnauthorized());
    }
    @Test void documentedDemoPasswordsMatchPackagedSeeds() throws Exception {
        try (var input = getClass().getResourceAsStream("/db/migration/V2__demo_accounts.sql")) {
            assertNotNull(input);
            String sql = new String(input.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
            var hashes = java.util.regex.Pattern.compile("\\$2a\\$10\\$[^']+").matcher(sql);
            assertTrue(hashes.find()); assertTrue(passwords.matches("admin123", hashes.group()));
            assertTrue(hashes.find()); assertTrue(passwords.matches("user123", hashes.group()));
        }
    }
    @Test void sameOriginProxyPreservesBrowserHostWithoutRelaxingCors() throws Exception {
        String origin = "http://127.0.0.1:49152";
        String credentials = "{\"username\":\"user\",\"password\":\"user123\"}";
        mvc.perform(post("http://backend:8080/api/auth/login").header("Origin", origin)
            .contentType("application/json").content(credentials))
            .andExpect(status().isForbidden()).andExpect(content().string("Invalid CORS request"));
        mvc.perform(post(origin + "/api/auth/login").header("Origin", origin)
            .contentType("application/json").content(credentials))
            .andExpect(status().isOk()).andExpect(jsonPath("$.data.user.username").value("user"));
        mvc.perform(post(origin + "/api/auth/login").header("Origin", "http://untrusted.example")
            .contentType("application/json").content(credentials))
            .andExpect(status().isForbidden()).andExpect(content().string("Invalid CORS request"));
    }
}
