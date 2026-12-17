# SmartStudy AI Pro

## Project Overview
SmartStudy AI Pro is a student-focused academic productivity platform that helps students organize subjects, generate adaptive study plans, track study sessions, recover missed sessions, and analyze academic progress.

## Main Features
1. User registration and authentication.
2. Personal subject management.
3. Adaptive study-plan generation.
4. Saving generated study plans.
5. Study-task completion and missed-task tracking.
6. Intelligent missed-session rescheduling.
7. Study analytics and performance recommendations.
8. College timetable generation as a separate backend capability.
9. Faculty availability and timetable conflict checking.

## Technology Stack
- Backend: FastAPI
- Database: SQLite
- ORM: SQLAlchemy
- Authentication: JWT
- Token algorithm: HS256
- API prefix: /api/v1

Exact dependency versions and frontend technologies remain to be verified.

## Backend Structure
- routes: API endpoints.
- models: Database models.
- schemas: Request and response schemas.
- algorithms: Study planning, intelligence and timetable algorithms.
- auth: Authentication and authorization.
- services: Email verification and password reset.
- utils: Shared utilities.

## Adaptive Intelligence
The study planner analyzes recent completed and missed sessions. When at least three sessions are recorded and completion is below 50 percent, it reduces daily workload by 25 percent, with a minimum of 30 minutes. This is rule-based adaptive logic, not a trained machine-learning model.

## Testing
The latest recorded backend test checkpoint was 64 passing tests. Further integration and deployment checks remain necessary.

## Security Notes
- Replace the development fallback SECRET_KEY before deployment.
- Use secure environment variables.
- Verify authentication, authorization and student data ownership.
- Configure production database and email services.

## Project Status
Core backend development is progressing. Frontend integration, deployment readiness and final end-to-end demonstration require separate verification.
