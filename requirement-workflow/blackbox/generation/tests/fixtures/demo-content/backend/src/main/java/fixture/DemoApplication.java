package fixture;

import java.util.Map;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
public class DemoApplication {
    public static void main(String[] args) { SpringApplication.run(DemoApplication.class, args); }
}

@Component
class Bootstrap implements CommandLineRunner {
    final JdbcTemplate db;
    Bootstrap(JdbcTemplate db) { this.db = db; }
    public void run(String... args) { initialize(); }
    void initialize() {
        db.execute("CREATE TABLE IF NOT EXISTS actors (id INT PRIMARY KEY, role VARCHAR NOT NULL, demo_password VARCHAR NOT NULL)");
        db.execute("CREATE TABLE IF NOT EXISTS work_items (id INT PRIMARY KEY, owner_id INT NOT NULL REFERENCES actors(id), label VARCHAR NOT NULL, state VARCHAR NOT NULL CHECK (state IN ('PENDING','APPROVED')))");
        db.execute("CREATE TABLE IF NOT EXISTS bootstrap_marker (id INT PRIMARY KEY)");
        if (db.queryForObject("SELECT COUNT(*) FROM bootstrap_marker", Integer.class) != 0) return;
        for (int id = 1; id <= 3; id++) {
            if (db.queryForObject("SELECT COUNT(*) FROM actors WHERE id=?", Integer.class, id) == 0)
                db.update("INSERT INTO actors VALUES (?,?,?)", id, id == 3 ? "REVIEWER" : "OWNER", "demo-only");
        }
        db.update("INSERT INTO work_items VALUES (1,1,'First sample','PENDING'),(2,2,'Reviewed sample','APPROVED')");
        db.update("INSERT INTO bootstrap_marker VALUES (1)");
    }
    void reset() {
        db.update("DELETE FROM work_items");
        db.update("DELETE FROM bootstrap_marker");
        initialize();
    }
    Map<String, Object> state() {
        return Map.of("actors", db.queryForObject("SELECT COUNT(*) FROM actors", Integer.class),
                "items", db.queryForObject("SELECT COUNT(*) FROM work_items", Integer.class),
                "states", db.queryForList("SELECT DISTINCT state FROM work_items ORDER BY state", String.class),
                "relationships", db.queryForObject("SELECT COUNT(*) FROM work_items w JOIN actors a ON w.owner_id=a.id", Integer.class));
    }
}

@RestController
class DemoState {
    final Bootstrap seed;
    DemoState(Bootstrap seed) { this.seed = seed; }
    @GetMapping("/state") Map<String, Object> state() { return seed.state(); }
}
