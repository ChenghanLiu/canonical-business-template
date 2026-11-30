# Controlled Demo Bootstrap Fixture

This is test-only Java/Spring Boot source, not a production app or a generated customer benchmark. It demonstrates native deterministic bootstrap with related records, two states and two roles. Fictional actor identities use the public test value demo-only; no authentication acceptance is claimed.

Prerequisites: Java 21 and Maven. Build with mvn clean package from backend. Start the JAR with --server.port=<free-port> and --spring.datasource.url=jdbc:h2:file:<new-test-directory>/demo. Open the local frontend root or /state. Stop the owned Java process after the test. The native reset test preserves actors and recreates the baseline. The test supplies its own deterministic binary image; no AI image model is used.
