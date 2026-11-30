package com.example.ops;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.context.annotation.Import;
import org.springframework.web.bind.annotation.*;
import java.nio.file.*;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties={"spring.datasource.url=jdbc:h2:mem:inventory;MODE=MySQL",
    "spring.datasource.driver-class-name=org.h2.Driver", "spring.jpa.hibernate.ddl-auto=create-drop",
    "spring.flyway.enabled=false"})
@Import(EndpointInventoryTest.AddedController.class)
class EndpointInventoryTest {
    @RestController static class AddedController {
        @GetMapping("/api/inventory-test/items/{id}") String item(@PathVariable String id) { return id; }
    }
    static final Path SNAPSHOT = Path.of("target", "test-inventory-" + UUID.randomUUID() + ".json").toAbsolutePath();
    @DynamicPropertySource static void inventoryOutput(DynamicPropertyRegistry properties) {
        properties.add("factory.endpoint-inventory", SNAPSHOT::toString);
    }
    @AfterAll static void cleanup() throws Exception { Files.deleteIfExists(SNAPSHOT); }
    @Autowired EndpointInventory inventory;
    @Autowired ObjectMapper json;
    @TempDir Path folder;

    @Test void actualSpringMappingsIncludeIdentityAndParameterizedMethodsDeterministically() throws Exception {
        var rows = inventory.rows();
        assertEquals(rows, inventory.rows());
        assertTrue(rows.stream().anyMatch(r -> r.get("method").equals("POST") && r.get("path").equals("/api/auth/login")));
        assertTrue(rows.stream().anyMatch(r -> r.get("method").equals("PUT") && r.get("path").equals("/api/admin/users/{id}")));
        var identities = rows.stream().map(r -> r.get("method") + " " + r.get("path")).collect(Collectors.toSet());
        assertEquals(rows.size(), identities.size(), "Mappings must be deduplicated");
        assertTrue(identities.containsAll(Set.of("POST /api/auth/login", "POST /api/auth/register",
            "GET /api/auth/me", "PUT /api/auth/password", "POST /api/auth/logout", "GET /api/admin/users",
            "POST /api/admin/users", "PUT /api/admin/users/{id}", "GET /api/admin/users/roles",
            "GET /api/admin/users/permissions")), "All baseline identity routes must remain present");
        assertTrue(identities.contains("GET /api/inventory-test/items/{id}"), "Added business controllers must be inventoried too");
        assertEquals(json.valueToTree(rows), json.readTree(Files.readString(SNAPSHOT)), "Snapshot must exist from startup, not a test-triggered export");
        Path output = folder.resolve("endpoints.json");
        inventory.export(output);
        assertEquals(json.valueToTree(rows), json.readTree(Files.readString(output)));
        assertFalse(Files.exists(folder.resolve("endpoints.json.pending")));
    }
}
