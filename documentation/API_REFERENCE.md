# SmartStudy AI Pro - API Reference

## Base URL
Local development: http://127.0.0.1:8000

API prefix: /api/v1

## Authentication
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Register a user |
| POST | /auth/login | Authenticate and obtain a token |
| GET | /users/me | Get current user profile |
| POST | /email/verify | Verify email |
| POST | /email/resend | Resend verification email |
| POST | /password/forgot | Request password reset |
| POST | /password/reset | Reset password |
| GET | /roles/my-permissions | Get current user permissions |

## Personal Study Management
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /personal-subjects/ | Create personal subject |
| GET | /personal-subjects/ | List personal subjects |
| PATCH | /personal-subjects/{subject_id} | Update personal subject |
| DELETE | /personal-subjects/{subject_id} | Delete personal subject |
| POST | /study-plans/generate | Generate adaptive study plan |
| POST | /study-plans/generate-and-save | Generate and save study plan |
| POST | /study-tasks/ | Create study task |
| GET | /study-tasks/ | List study tasks |
| PATCH | /study-tasks/{task_id}/status | Update task status |
| POST | /study-tasks/{task_id}/reschedule | Reschedule a task |
| GET | /study-tasks/analytics | Get study analytics |
| GET | /study-tasks/intelligence | Get student performance insights |

## College Timetable Management
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /colleges/ | Create college |
| GET | /colleges/ | List colleges |
| POST | /departments/ | Create department |
| GET | /departments/ | List departments |
| POST | /subjects/ | Create academic subject |
| GET | /subjects/ | List academic subjects |
| POST | /faculty/ | Create faculty |
| GET | /faculty/ | List faculty |
| POST | /students/ | Create student record |
| GET | /students/ | List student records |
| POST | /faculty-availability/ | Create faculty availability |
| GET | /faculty-availability/ | Retrieve faculty availability |
| POST | /timetable/ | Create timetable entry |
| GET | /timetable/ | Retrieve timetable entries |
| POST | /timetable-generator/generate | Generate college timetable |

All endpoint paths above are relative to /api/v1.

## Health and Root
| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API welcome and status |
| GET | /health | Health check |

## Interactive API Documentation
When the backend is running, visit:
http://127.0.0.1:8000/docs

## Notes
- Protected endpoints require appropriate authentication.
- Request and response formats are defined in the app/schemas directory.
- Confirm individual endpoint permissions and parameters in the source code or Swagger documentation before integration.
