# Week 3 — Blog Platform API

FastAPI and SQLite backend for a small blog platform. This folder keeps the Week 3 work separate from the earlier TaskPilot assignments.

## Features
- User registration and login with signed JWT bearer tokens
- PBKDF2-HMAC-SHA256 password hashing
- Post create, read, update and delete operations
- Ownership checks before editing or deleting a post
- Comments and likes, with duplicate-like protection
- Pagination and title/content search
- Per-client request rate limiting
- Pydantic validation and HTTP error responses
- Interactive Swagger UI at /docs
- Normalised social media SQL schema and URL shortener design notes

## Run locally
Use Python 3.10 or newer. From the repository root:

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r week3/requirements.txt
    uvicorn week3.app.main:app --reload

Open http://127.0.0.1:8000/docs to explore the API. The local SQLite database is created automatically.

## Main endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Create an account |
| POST | /auth/login | Get a JWT token |
| GET | /users/me | View signed-in user |
| POST | /posts | Create a post |
| GET | /posts | Search and paginate posts |
| GET | /posts/{id} | Get one post |
| PATCH | /posts/{id} | Update own post |
| DELETE | /posts/{id} | Delete own post |
| POST and GET | /posts/{id}/comments | Add or list comments |
| POST and DELETE | /posts/{id}/like | Like or unlike a post |
| GET | /posts/{id}/likes | Count likes |

## Authentication
Register, then log in. Copy the access_token from the response. In Swagger, click Authorize and enter Bearer followed by a space and the token.

## Tests
    python -m pytest week3/tests -v

Tests use a separate in-memory SQLite database. Run them locally before treating the assignment as verified.

## Deployment
A Render blueprint is provided in render.yaml. Set a strong random JWT_SECRET before deployment. The included in-memory rate limiter is for a single-instance demo; a multi-instance deployment should use Redis for shared rate-limit state.

## Supporting work
- docs/social_media_schema.sql contains a normalised social application schema.
- docs/url_shortener_design.md documents the URL shortener architecture and API contract.
