FROM maven:3.9.9-eclipse-temurin-21 AS build
WORKDIR /workspace/backend
COPY backend/pom.xml .
RUN mvn -q -DskipTests dependency:go-offline
COPY backend/src ./src
RUN mvn -q -DskipTests package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /workspace/backend/target/canonical-business-template-0.1.0.jar /app/app.jar
COPY config/demo-media.yaml /app/config/demo-media.yaml
COPY config/ui-dna.yaml /app/config/ui-dna.yaml
COPY demo-assets /app/demo-assets
RUN mkdir -p /app/uploads /app/config /app/demo-assets
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
