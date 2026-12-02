<div align="center">

# IronForge — Fitness & Bodybuilding Blog Platform

**A modern fitness and bodybuilding publishing platform built with Python and Flask, featuring clean architecture, secure authentication, role-based access control, dynamic content management, and a responsive editorial experience.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/Flask--SQLAlchemy-3.1.1-D71F00?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Pytest](https://img.shields.io/badge/Pytest-8.3.3%20(13%20Passing)-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)

<br>

![IronForge Homepage](docs/screenshots/homepage-hero.png)

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Screenshots](#2-screenshots)
3. [Key Features](#3-key-features)
4. [Technology Stack](#4-technology-stack)
5. [Architecture](#5-architecture)
6. [Project Structure](#6-project-structure)
7. [Database Design](#7-database-design)
8. [Authentication & Authorization](#8-authentication--authorization)
9. [Installation](#9-installation)
10. [Configuration](#10-configuration)
11. [Database Setup](#11-database-setup)
12. [Running the Application](#12-running-the-application)
13. [Admin Dashboard](#13-admin-dashboard)
14. [Testing](#14-testing)
15. [Best Practices](#15-best-practices)
16. [Future Improvements](#16-future-improvements)
17. [Contributing](#17-contributing)
18. [License](#18-license)

---

## 1. Overview

**IronForge** is a full-stack Fitness, Bodybuilding, and Strength Training editorial platform built with Python and Flask. It delivers a magazine-style public reading experience paired with a role-protected administration dashboard for managing articles, workout programs, categories, media uploads, users, and community moderation.

### Application Workflow

1. **Visitors** land on the single-page editorial homepage to browse **Our Picks**, **New Workouts**, **Top Programs**, and **Fitness Updates**, search articles, or subscribe to the newsletter.
2. **Readers** open dedicated article detail pages featuring structured rich-text content, author bios, reading times, difficulty levels, and related articles.
3. **Registered Users** sign in to rate articles (strictly one rating per user per article), post/edit/delete their own comments, and customize their profile.
4. **Administrators** access the secured `/admin/dashboard` to create, edit, schedule, preview, publish, unpublish, and delete articles, upload images, manage workout programs and categories, moderate comments, and administer user roles.
5. **Published Content** becomes immediately visible on the public site, while `draft` and future `scheduled` articles remain hidden from public visitors.

---

## 2. Screenshots

### Homepage & Mobile Responsive View

| Desktop Editorial Homepage | Mobile Responsive View (`390x844`) |
| :---: | :---: |
| ![Desktop Homepage](docs/screenshots/homepage-hero.png) | ![Mobile Homepage](docs/screenshots/mobile-homepage.png) |

### Article & Program Detail Pages

| Article Detail View | Training Program Detail View |
| :---: | :---: |
| ![Article Detail](docs/screenshots/article-detail.png) | ![Program Detail](docs/screenshots/program-detail.png) |

### Authentication Pages

| Sign In | Create Account |
| :---: | :---: |
| ![Login Page](docs/screenshots/login-page.png) | ![Register Page](docs/screenshots/register.png) |

> **Admin Dashboard Screenshot Checklist** (requires signing in after running `flask create-admin`):
> - `docs/screenshots/admin-dashboard.png` (`/admin/dashboard`)
> - `docs/screenshots/admin-articles.png` (`/admin/articles`)
> - `docs/screenshots/admin-create-article.png` (`/admin/articles/new`)
> - `docs/screenshots/admin-categories.png` (`/admin/categories`)
> - `docs/screenshots/admin-users.png` (`/admin/users`)

---

## 3. Key Features

### Public Website
- **Single-Page Editorial Homepage**: Sticky responsive navbar with smooth section scrolling, live search bar, Hero showcase, **Our Picks**, **New Workouts**, **Top Programs**, **Fitness Updates**, and **Newsletter** subscription.
- **Article Detail Pages**: Breadcrumb navigation, category badge, headline & subtitle, author avatar & bio, publication/update dates, reading time, difficulty, target muscle group, featured & embedded gallery images, share actions, and related articles.
- **Category & Search Archives**: Paginated category filtering (`/category/<slug>`) and keyword search (`/search?q=...`).
- **Health Endpoint**: `/health` JSON endpoint reporting database connectivity and published article count.

### User Features
- **Account Management**: Registration, login, logout, and profile editing (username, bio, profile photo upload).
- **Article Ratings**: 1-to-5 star rating system enforcing one rating per user per article.
- **Comments**: Authenticated users can post comments and edit or delete their own comments.

### Administration (`/admin/dashboard`)
- **Overview Metrics**: Counts for total/published/draft/scheduled articles, registered users, comments, ratings, programs, and active newsletter subscribers.
- **Complete Article CRUD**: Create, edit, delete, preview, publish, unpublish, and schedule articles with a Quill rich-text editor, inline image uploads, and SEO fields (`seo_title`, `seo_description`).
- **Modular Management**: Dedicated pages for **Categories**, **Workout Programs**, **Media Library** (`static/uploads/`), **Users & Roles**, **Comments Moderation** (`approved` / `pending` / `rejected`), **Ratings**, and **Newsletter Subscribers**.

---

## 4. Technology Stack

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.12 | Core programming language |
| Flask | 3.0.3 | Web framework & Application Factory |
| Flask-SQLAlchemy | 3.1.1 | ORM and relational database mapping |
| Flask-Migrate | 4.0.7 | Alembic schema migrations |
| Flask-Login | 0.6.3 | User session management |
| Flask-WTF / WTForms | 1.2.1 / 3.1.2 | Form validation & CSRF protection |
| email-validator | 2.2.0 | Email format validation |
| Flask-Limiter | 3.8.0 | Rate limiting on authentication endpoints |
| Bleach | 6.1.0 | Server-side HTML sanitization (XSS prevention) |
| Pillow | 10.4.0 | Image byte verification on file uploads |
| python-dotenv | 1.0.1 | Environment variable loading |
| Gunicorn | 22.0.0 | Production WSGI HTTP server |
| Pytest | 8.3.3 | Automated test suite |
| Jinja2 / HTML5 / CSS3 / JS | — | Server-side templates & responsive editorial UI |
| Docker & Docker Compose | — | Containerized build & execution |

---

## 5. Architecture

The application follows **MVC** and **Clean Architecture** principles using the **Flask Application Factory** (`create_app`), **Blueprints**, **Service Layer**, **Repository Layer**, and **Form/Decorator separation**.

```mermaid
flowchart TD
    A[Browser / Client] --> B[Jinja2 Templates & Static Assets]
    B --> C[Flask Controllers / Blueprints]
    C --> D[Flask-WTF Validation & RBAC Decorators]
    D --> E[Service Layer]
    E --> F[Repository Layer]
    F --> G[SQLAlchemy ORM Models]
    G --> H[(SQLite / Relational DB)]
```

### Layer Responsibilities
- **Presentation Layer (`app/templates/`, `app/static/`)**: Modular Jinja2 templates (`base.html`, reusable partials in `components/`, public, auth, error, and admin views) paired with custom CSS3 and vanilla JS.
- **Controller Layer (`app/controllers/`)**: Six Flask Blueprints (`main`, `auth`, `article`, `rating`, `comment`, `admin`) handling HTTP routing, request parsing, and response rendering.
- **Service Layer (`app/services/`)**: Business rules for authentication (`AuthService`), slug generation/HTML sanitization/publishing (`ArticleService`), rating uniqueness (`RatingService`), secure image validation (`ImageService`), and admin user management (`UserService`).
- **Repository Layer (`app/repositories/`)**: Encapsulated SQLAlchemy queries for articles, users/roles, and categories.
- **Model Layer (`app/models/`)**: Database entities, foreign keys, check/unique constraints, and helper properties.

---

## 6. Project Structure

```text
flask_mongodb_blog/
├── app/
│   ├── __init__.py                 # Application Factory, error handlers, security headers
│   ├── extensions.py               # Central extension initialization (db, migrate, login, csrf, limiter)
│   ├── cli.py                      # CLI commands: `flask create-admin` & `flask seed-db`
│   ├── models/                     # Role, User, Category, Article, Rating, Comment, WorkoutProgram, Newsletter
│   ├── repositories/               # ArticleRepository, UserRepository, CategoryRepository
│   ├── services/                   # AuthService, ArticleService, RatingService, ImageService, UserService
│   ├── forms/                      # auth_forms.py, article_forms.py, comment_forms.py, admin_forms.py
│   ├── decorators/                 # permissions.py (`@admin_required`, `@role_required`)
│   ├── controllers/                # main, auth, article, rating, comment, admin Blueprints
│   ├── templates/                  # base.html, components/, home/, articles/, auth/, admin/, errors/
│   └── static/                     # css/main.css, js/main.js, images/ (male-only fitness photography), uploads/
├── docs/
│   └── screenshots/                # Real application screenshots
├── migrations/                     # Alembic migration scripts
├── tests/                          # pytest suite (conftest, test_auth, test_permissions, test_articles, test_admin)
├── config.py                       # Development, Testing, and Production configurations
├── run.py                          # WSGI entrypoint
├── requirements.txt                # Pinned Python dependencies
├── .env.example                    # Environment variable template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 7. Database Design

```mermaid
erDiagram
    ROLE ||--o{ USER : assigns
    USER ||--o{ ARTICLE : authors
    CATEGORY ||--o{ ARTICLE : categorizes
    USER ||--o{ RATING : submits
    ARTICLE ||--o{ RATING : receives
    USER ||--o{ COMMENT : writes
    ARTICLE ||--o{ COMMENT : contains

    ROLE {
        int id PK
        string name UK
    }
    USER {
        int id PK
        string username UK
        string email UK
        string password_hash
        int role_id FK
        string profile_image
        text bio
        datetime created_at
        boolean is_active
    }
    CATEGORY {
        int id PK
        string name UK
        string slug UK
        text description
    }
    ARTICLE {
        int id PK
        string title
        string slug UK
        string subtitle
        text description
        text content
        string featured_image
        text additional_images
        int author_id FK
        int category_id FK
        string status
        boolean is_featured
        int reading_time
        string difficulty
        string target_muscle
        datetime published_at
    }
    RATING {
        int id PK
        int user_id FK
        int article_id FK
        int score
        datetime created_at
    }
    COMMENT {
        int id PK
        int user_id FK
        int article_id FK
        text content
        string status
        datetime created_at
    }
    WORKOUT_PROGRAM {
        int id PK
        string title
        string slug UK
        text description
        string image
        string duration
        string difficulty
        string target_muscles
        float rating
    }
    NEWSLETTER {
        int id PK
        string email UK
        datetime subscribed_at
        boolean is_active
    }
```

### Key Constraints & Integrity
- **Unique Constraints**: `users.username`, `users.email`, `articles.slug`, `categories.slug`, `workout_programs.slug`, `newsletters.email`, and composite `UniqueConstraint("user_id", "article_id")` on `ratings`.
- **Check Constraint**: `score >= 1 AND score <= 5` on `ratings`.
- **Cascades & Indexes**: Deleting an `Article` or `User` cascades to associated `ratings` and `comments`; foreign keys, slugs, and status columns are indexed.

---

## 8. Authentication & Authorization

- **Password Hashing**: `werkzeug.security.generate_password_hash` and `check_password_hash`.
- **Session & Cookie Security**: `HttpOnly`, `SameSite=Lax`, and configurable `SESSION_COOKIE_SECURE`.
- **CSRF Protection**: Enforced globally via `Flask-WTF` `CSRFProtect`.
- **Rate Limiting**: Applied to `/auth/register` (`10/min`) and `/auth/login` (`15/min`) via `Flask-Limiter`.
- **XSS & Upload Security**: Rich-text HTML is sanitized with `bleach`; uploaded images are validated by extension and verified via `Pillow` (`Image.open(...).verify()`) with UUID filenames.
- **Server-Side RBAC**: Protected via `@admin_required` and `@role_required` decorators in [permissions.py](app/decorators/permissions.py).

| Action | Visitor | Regular User | Administrator |
|---|:---:|:---:|:---:|
| View published articles & programs | Yes | Yes | Yes |
| View draft / scheduled articles | No | No | Yes |
| Register / Sign in | Yes | — | — |
| Rate articles (1 per user) | No | Yes | Yes |
| Post / edit / delete own comments | No | Yes | Yes |
| Access `/admin/dashboard` | No | No (403) | Yes |
| Create / edit / delete / publish articles | No | No (403) | Yes |
| Manage categories, programs, users, media | No | No (403) | Yes |
| Moderate comments & newsletter subscribers | No | No (403) | Yes |

---

## 9. Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd flask_mongodb_blog
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 10. Configuration

Copy `.env.example` to `.env` and set your environment variables:

```powershell
Copy-Item .env.example .env
```

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=replace-with-a-long-random-secret-key
DATABASE_URL=sqlite:///fitness_blog.db

# Optional initial admin credentials for `flask create-admin`
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@ironforge.fit
ADMIN_PASSWORD=

MAX_CONTENT_LENGTH=5242880
RATELIMIT_ENABLED=true
```

---

## 11. Database Setup

### Apply migrations

```powershell
$env:FLASK_APP = "run.py"
flask db upgrade
```

### Seed sample fitness data

Populates 4 categories, 6 workout programs, and 12 fitness articles with locally stored male-only athlete photography:

```powershell
flask seed-db
```

### Create an Administrator account

No admin password is ever hardcoded. Run the interactive CLI command (or supply `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` in `.env`):

```powershell
flask create-admin
```

---

## 12. Running the Application

### Local Development

```bash
python run.py
```

Access the site at `http://127.0.0.1:5000`.

### Docker Compose

```bash
docker compose up -d --build
```

Create an administrator inside the running container:

```bash
docker compose exec -it web flask create-admin
```

---

## 13. Admin Dashboard

Administrators manage all platform content at `/admin/dashboard` without touching the database directly.

```mermaid
flowchart TD
    A[Admin Login] --> B[Admin Dashboard]
    B --> C[Create Article]
    C --> D[Rich Text, Images, SEO & Metadata]
    D --> E[Save as Draft or Scheduled]
    E --> F[Preview Article]
    F --> G{Ready to Publish?}
    G -->|No| H[Edit Article]
    H --> F
    G -->|Yes| I[Publish Article]
    I --> J[Visible on Public Homepage]
```

---

## 14. Testing

The test suite uses `pytest` with an isolated in-memory SQLite database (`TestingConfig`):

- `tests/test_auth.py`: Registration, password hashing, duplicate email prevention, login, logout.
- `tests/test_permissions.py`: Anonymous & regular user blocking on `/admin/*`, draft visibility enforcement.
- `tests/test_articles.py`: Ratings duplicate prevention & average calculation, comment ownership & moderation, newsletter subscription, `/health`.
- `tests/test_admin.py`: Admin article CRUD, XSS `<script>` stripping, disguised executable upload rejection vs. valid PNG upload, category & program management.

Run all tests:

```bash
python -m pytest -v
```

Latest verified run: **13 passed in 8.77s**.

---

## 15. Best Practices

- **Separation of Concerns & MVC**: Routes in `controllers/` delegate business rules to `services/` and queries to `repositories/`.
- **Application Factory & Blueprints**: Eliminates circular imports and enables isolated `TestingConfig`.
- **Security by Default**: Werkzeug password hashing, CSRF tokens, rate limiting, `bleach` HTML sanitization, Pillow image verification, and server-side RBAC decorators.
- **Database Migrations**: Schema changes are version-controlled under `migrations/` via Alembic.

---

## 16. Future Improvements

*(Planned — not yet implemented)*

- RESTful JSON API with JWT authentication for mobile clients.
- PostgreSQL Docker service profile for multi-worker production deployments.
- Automated email dispatch for newsletter campaigns and comment notifications.
- CI/CD pipeline with GitHub Actions running `pytest` and linting on pull requests.
- Cloud object storage (S3 / Cloudflare R2) for uploaded media.

---

## 17. Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add/update tests in `tests/`.
4. Verify all tests pass: `python -m pytest -v`
5. Commit with a clear message: `git commit -m "feat: describe your change"`
6. Push and open a Pull Request.

---

## 18. License

No `LICENSE` file is currently present in this repository. Please choose and add a license (such as **MIT** or **Apache-2.0**) before publishing.
