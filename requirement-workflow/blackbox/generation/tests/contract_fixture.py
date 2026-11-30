"""Canonical structural fixture; command execution is separately controlled by tests."""
import json
from pathlib import Path


def write_canonical(workspace):
    root = Path(workspace)
    files = {
        "backend/pom.xml": '<project><parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>3.3.4</version></parent></project>',
        "backend/src/main/java/App.java": 'class App {}\n',
        "backend/Dockerfile": 'FROM eclipse-temurin:21\nEXPOSE 8080\n',
        "frontend/Dockerfile": 'FROM nginx:alpine\nCOPY dist /usr/share/nginx/html\nEXPOSE 80\n',
        "frontend/src/main.js": 'import { createApp } from "vue";\n',
        "frontend/package.json": json.dumps({"scripts": {"build": "vite build", "dev": "vite --host 0.0.0.0"},
            "dependencies": {"vue": "3"}, "devDependencies": {"vite": "6"}}),
        "README.md": 'Start: docker compose up --build. Access: http://localhost. Stop: docker compose down.\n',
        "docker-compose.yml": json.dumps({"services": {
            "api": {"build": {"context": "./backend"}, "expose": ["8080"]},
            "web": {"build": {"context": "./frontend"}, "expose": ["80"]}}}),
    }
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def compose_config(command, cwd, timeout):
    assert command[:2] == ["docker", "compose"], command
    assert command[-3:] == ["config", "--format", "json"], command
    config = json.loads((Path(cwd) / "docker-compose.yml").read_text())
    for service in config["services"].values():
        if service.get("build"):
            service["build"]["context"] = str((Path(cwd) / service["build"]["context"]).resolve())
    return {"status": "PASS", "exitCode": 0, "stdout": json.dumps(config), "stderr": "", "durationSeconds": 0}
