# 宠康家宠物医院预约与就诊管理系统

宠康家宠物医院预约与就诊管理系统是一套面向宠物医院日常运营的前后端分离管理系统，覆盖会员、兽医、前台和管理员的常用工作流。

## Major Capabilities

- 会员账号登录、个人中心、宠物档案和预约信息管理
- 医生工作台、任务查看和服务记录处理
- 前台运营管理、预约处理、通知、反馈和资源信息维护
- 管理员后台、人员和业务数据管理、运营图表
- 媒体、论坛、公告、横幅和基础内容管理

## Tech Stack

- Backend: Spring Boot 3, Spring Security, Spring Data JPA, Flyway, MySQL
- Frontend: Vue 3, Vue Router, Pinia, Element Plus, Vite
- Runtime: Docker Compose with MySQL, backend API, and nginx-served frontend

## Prerequisites

- JDK 21
- Maven 3.9+
- Node.js 20+
- Docker Desktop or Docker Engine with Compose

## Configuration

Copy `.env.example` to `.env` for local Docker usage and adjust ports, database credentials, CORS origins, upload limits, and JWT secret values as needed. The checked-in `.env.example` contains local/demo placeholders only.

## Build

```bash
cd backend
mvn package

cd ../frontend
npm ci
npm run build
```

## Run With Docker

```bash
docker compose up -d --build
```

Default local URLs:

- Frontend: http://localhost:8094
- Backend health: http://localhost:8093/actuator/health

## Demo Accounts

The local demo seed includes these accounts for evaluation:

| Role | Username | Password |
| --- | --- | --- |
| OWNER | owner1 | user123 |
| VET | vet1 | user123 |
| RECEPTION | reception1 | user123 |
| ADMIN | admin1 | user123 |

Use production-grade credentials and secrets before deploying outside a local demo environment.

## Maintenance

- Database schema changes are managed through Flyway migrations in `backend/src/main/resources/db/migration`.
- Uploaded files are stored in the Docker `uploads` volume.
- Frontend API traffic is proxied through nginx to the backend container in Docker.
