package fixture;

import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import static org.junit.jupiter.api.Assertions.*;

class BootstrapTest {
    @TempDir Path directory;
    ConfigurableApplicationContext start() {
        return new SpringApplicationBuilder(DemoApplication.class).web(WebApplicationType.NONE).run(
                "--spring.datasource.url=jdbc:h2:file:" + directory.resolve("demo"),
                "--spring.main.banner-mode=off", "--logging.level.root=ERROR");
    }
    @Test void coherentRelatedEntitiesRolesAndWorkflowStates() {
        try (var context = start()) {
            var seed = context.getBean(Bootstrap.class);
            assertEquals(3, seed.state().get("actors"));
            assertEquals(2, seed.state().get("relationships"));
            assertEquals(List.of("APPROVED", "PENDING"), seed.state().get("states"));
            assertEquals(List.of("OWNER", "REVIEWER"), seed.db.queryForList("SELECT DISTINCT role FROM actors ORDER BY role", String.class));
        }
    }
    @Test void realRestartDoesNotDuplicateOrOverwriteUserChanges() {
        try (var context = start()) {
            context.getBean(Bootstrap.class).db.update("UPDATE work_items SET label='User changed' WHERE id=1");
        }
        try (var context = start()) {
            var seed = context.getBean(Bootstrap.class);
            assertEquals(2, seed.state().get("items"));
            assertEquals("User changed", seed.db.queryForObject("SELECT label FROM work_items WHERE id=1", String.class));
        }
    }
    @Test void cleanAcceptanceResetRestoresBaselineAndPreservesActors() {
        try (var context = start()) {
            var seed = context.getBean(Bootstrap.class);
            var before = seed.state();
            seed.db.update("INSERT INTO work_items VALUES (3,1,'Created by acceptance','PENDING')");
            seed.db.update("UPDATE work_items SET state='APPROVED' WHERE id=1");
            seed.reset();
            assertEquals(before, seed.state());
            seed.reset();
            assertEquals(before, seed.state());
        }
    }
}
