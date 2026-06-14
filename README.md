# 🔐 VocabVault

> **Secure your words. Unlock your fluency.**
> A cozy, immersive, 3D-enhanced vocabulary learning app for German learners.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Structure](#project-structure)
3. [Architecture Principles](#architecture-principles)
4. [Design System](#design-system)
5. [How to Add a New Feature (in parallel)](#how-to-add-a-new-feature)
6. [Environment Variables](#environment-variables)
7. [Running Tests](#running-tests)
8. [Roadmap](#roadmap)

---

## Quick Start

```bash
# 1. Clone & enter
git clone <repo-url> vocabvault
cd vocabvault

# 2. Create virtual environment
python -m venv venv
venv/Scripts/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env – at minimum set SECRET_KEY
# Leave DATABASE_URL empty to use SQLite locally

# 5. Migrate & run
python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py runserver
```

Visit **http://127.0.0.1:8000** → you'll see the landing page with the 3D word cloud.

---

## Project Structure

```
vocabvault/
│
├── config/                     # Django project config (not an app)
│   ├── settings/
│   │   ├── base.py             # Shared settings (all envs)
│   │   ├── dev.py              # Development overrides (SQLite by default)
│   │   └── prod.py             # Production overrides (to be created)
│   ├── urls.py                 # Root URL conf – one line per feature app
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/                   # 🔑 AUTH APP (login, signup, dashboard, user model)
│   ├── migrations/
│   ├── models.py               # Custom User (xp, level, streak)
│   ├── forms.py                # SignUpForm, LoginForm
│   ├── views.py                # landing, signup, login, logout, dashboard
│   ├── urls.py                 # app_name = "accounts"
│   └── admin.py
│
├── vocabulary/                 # 📚 FEATURE: Vocabulary Notes (FULLY INDEPENDENT)
│   ├── migrations/
│   ├── models.py               # VocabularyNote, Tag
│   ├── forms.py                # VocabularyNoteForm
│   ├── views.py                # vault, note_create, note_edit, note_delete, note_api
│   ├── urls.py                 # app_name = "vocabulary"
│   └── admin.py
│
│   # ── Future feature apps (add one folder each) ──
│   # flashcards/               # Independent. Reads VocabularyNote via ORM only.
│   # quizzes/                  # Independent. Reads VocabularyNote via ORM only.
│   # daily/                    # Independent. Reads VocabularyNote via ORM only.
│
├── static/
│   ├── css/
│   │   └── theme.css           # 🎨 SHARED design system (tokens, utilities, animations)
│   └── js/
│       ├── theme.js            # 🌙 Dark/light toggle, CSRF helper, flash auto-dismiss
│       └── scene.js            # 🌐 Three.js 3D word cloud scene
│
├── templates/
│   ├── base/
│   │   ├── base.html           # Minimal HTML shell (fonts, CSS, JS)
│   │   └── app_shell.html      # Authenticated layout (header, sidebar, main)
│   ├── accounts/
│   │   ├── landing.html        # Public landing page with 3D scene
│   │   ├── login.html
│   │   ├── signup.html
│   │   └── dashboard.html
│   └── vocabulary/
│       ├── vault.html          # Word list with search/filter
│       └── note_form.html      # Add / Edit word form
│
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## Architecture Principles

### 1. Every feature is its own Django app
- One app = one folder = independently runnable and testable.
- Feature apps **never import each other**.
- They only import from `accounts` (for the User FK) and Django itself.

### 2. Communication between features happens via the ORM
- `flashcards` wants a word → query `VocabularyNote.objects.filter(user=...)`. Done.
- No function calls across app boundaries. No shared service layer needed yet.

### 3. The shared design system lives in `static/css/theme.css`
- Every page gets `theme.css` via `base.html`. It defines CSS variables.
- Per-page styles live in `<style>` blocks inside each template.
- To change a colour site-wide: edit one CSS variable in `theme.css`.

### 4. Templates extend two base templates
| Base | Used by |
|------|---------|
| `base/base.html` | Public pages (landing, login, signup) |
| `base/app_shell.html` | Authenticated pages (dashboard, vault, …) |

### 5. The 3D scene is purely decorative and optional
- It lives in `static/js/scene.js` and is loaded only on `landing.html`.
- `VVScene.init(canvasId)` / `VVScene.destroy()` – no global state pollution.

---

## Design System

### CSS Variables (from `theme.css`)

| Variable | Light | Dark | Purpose |
|----------|-------|------|---------|
| `--bg-base` | lavender gradient | deep blue gradient | Page background |
| `--bg-card` | white glass | dark glass | Card / panel backgrounds |
| `--bg-glass` | white 15% | black 20% | Blur glass elements |
| `--text-primary` | `#2D3748` | `#E2E8F0` | Body text |
| `--text-secondary` | `#8B9AAF` | `#A8D0F7` | Captions, labels |
| `--clr-blue` | `#70B8F5` | same | Brand blue |
| `--clr-gold` | `#FFB84D` | same | CTA / gamification |
| `--clr-mint` | `#7ED8C7` | same | Success / easy |

### Shared CSS Classes

```css
.glass          /* blurred glass panel */
.text-grad      /* gradient brand text */
.card           /* standard card */
.card-hover     /* card + lift-on-hover */
.btn            /* base button */
.btn-brand      /* blue gradient button */
.btn-cta        /* gold/orange CTA button */
.btn-ghost      /* transparent button */
.btn-danger     /* red delete button */
.field          /* form input / textarea */
.tag-pill       /* small coloured tag chip */
.pulse-glow     /* glowing animation */
.float          /* gentle floating animation */
.fade-in        /* fade + slide-up entrance */
```

### Per-page customisation

```html
<!-- In any template, override tokens just for that page: -->
<style>
  :root {
    --page-accent: var(--clr-orange);
  }
  /* Your page styles below */
</style>
```

---

## How to Add a New Feature

Say you're building **Flashcards**. Here are the exact steps — your partner can do this in parallel without touching your code.

### Step 1 – Create the app
```bash
python manage.py startapp flashcards
```

### Step 2 – Register it
In `config/settings/base.py`, add to `LOCAL_APPS`:
```python
"flashcards",
```

### Step 3 – Mount its URLs
In `config/urls.py`, add one line:
```python
path("flashcards/", include("flashcards.urls", namespace="flashcards")),
```

### Step 4 – Add a sidebar link
In `templates/base/app_shell.html`, add inside the Features `<ul>`:
```html
<li>
  <a href="{% url 'flashcards:index' %}"
     class="sidebar-link {% if request.resolver_match.namespace == 'flashcards' %}active{% endif %}">
    <i class="fas fa-clone"></i> Flashcards
  </a>
</li>
```

### Step 5 – Build the feature
- `flashcards/models.py` – your models (e.g. `FlashcardSession`)
- `flashcards/views.py` – your views
- `flashcards/urls.py` – `app_name = "flashcards"`
- `templates/flashcards/` – your templates (extend `base/app_shell.html`)

### Step 6 – Access vocabulary data
```python
# In flashcards/views.py – import VocabularyNote directly from vocabulary
from vocabulary.models import VocabularyNote

notes = VocabularyNote.objects.filter(user=request.user).order_by("?")[:10]
```

That's it. **No other files need to change.**

---

## Environment Variables

Copy `.env.example` to `.env` and fill in:

```env
SECRET_KEY=your-secret-key-here

# Leave blank to use SQLite (good for local dev)
DATABASE_URL=

# Production PostgreSQL example:
# DATABASE_URL=postgresql://user:pass@host:5432/vocabvault
```

---

## Running Tests

Each app has its own `tests.py`. Run them independently:

```bash
# All tests
python manage.py test

# One feature only
python manage.py test vocabulary
python manage.py test accounts
```

---

## Roadmap

| Feature | Status | App |
|---------|--------|-----|
| Vocabulary Notes | ✅ Done | `vocabulary` |
| Flashcards (spaced repetition) | 🔜 Next | `flashcards` |
| XP Quizzes | 🔜 Soon | `quizzes` |
| Daily Word | 🔜 Soon | `daily` |
| Progress Analytics | 🔜 Soon | `progress` |
| Social / Leaderboard | 💭 Later | `social` |

---

## Tech Stack

- **Backend:** Django 5.x, Python 3.12+
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **Frontend:** Vanilla HTML/CSS/JS + Three.js for 3D
- **Styling:** Custom CSS design system (no Tailwind dependency in production)
- **Auth:** Django built-in (`AbstractUser`)
