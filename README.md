# MyLearns — 3D Gamified Language Learning Platform

> **"Learn Languages. Explore Worlds. Unlock Your Potential."**

![MyLearns — Learn Languages. Explore Worlds.](static/img/mylearns_banner.jpg)

MyLearns is a full-stack **Python Django** language-learning web application combining a dark wine-red (`#4B001F`), burgundy (`#270010`), obsidian (`#090909`), and ivory aesthetic with an interactive **3D rigged AI language tutor** (`Three.js` + `Xbot.glb` + `AnimationMixer`), a **lip-synced talking host (`Leo`)**, **12 global languages**, **10 interactive learning modules**, and full gamification (XP, levels, daily streaks, badges, missions, and leaderboards).

---

## Features

- **Real Django Authentication** — Sign up, log in by username or email, log out, manage profiles, daily XP goals, reminders, and 3D avatar outfits.
- **12 Global Languages** — English, Japanese, Korean, French, German, Spanish, Chinese, Hindi, Tamil, Arabic, Italian, and Portuguese with search, multi-language enrollment, switching, and independent progress tracking.
- **10 Interactive Learning Modules** — Vocabulary (3D flip flashcards), Alphabet & Pronunciation, Grammar, Speaking Studio, Listening Comprehension, Reading, Writing, Translation (+ live phrasebook lookup), Daily Challenges, and Quizzes.
- **Interactive 3D Tutor World (`/learn/world/`)** — Mixamo-rigged `Xbot.glb` character walking and sprinting across 6 spatial learning zones (`Conversation`, `Vocabulary`, `Speaking`, `Listening`, `Grammar`, `Quiz Arena`), paired with smooth skeletal + procedural animations (`idle`, `walk`, `run`, `wave`, `talk`, `listen`, `think`, `ask`, `celebrate`).
- **Talking Host (`Leo`)** — Pixel-aligned lip-sync & blinking companion synced with the Web Speech API (text-to-speech & speech recognition where supported).
- **Ask Your Tutor & Answer Evaluation** — Database-backed conversational tutor APIs (`/learn/api/tutor/chat/`, `/learn/api/tutor/check/`, `/learn/api/tutor/zone/...`) that explain grammar, word meanings, translations, and score spoken or typed answers with constructive feedback and real XP rewards.
- **Gamification** — XP progression, automatic level-ups with confetti modals, daily streaks, claimable daily missions, unlockable collector badges, and a global leaderboard.

---

## Tech Stack

- **Backend:** Python 3.12, Django 5.2
- **Database:** SQLite (local default), PostgreSQL-compatible via environment variables
- **Frontend:** HTML5, Vanilla CSS, JavaScript
- **3D & Motion:** Three.js r128 (vendored locally), `GLTFLoader`, `Xbot.glb`, GSAP + ScrollTrigger
- **Voice:** Browser Web Speech API (`SpeechSynthesis` & `SpeechRecognition`)

---

## Folder Structure

```text
mylearns/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── config/                    # Django project settings, URLs, WSGI/ASGI
├── apps/
│   ├── core/                  # Landing page, Features, About, Search, /api/roadmap/
│   ├── accounts/              # Registration, Login, Logout, Profile, Settings
│   ├── languages/             # 12 Languages catalog, Add/Switch/Remove
│   ├── learning/              # Dashboard, 10 Modules, 3D Tutor World & APIs
│   └── gamification/          # XP, Levels, Streaks, Badges, Daily Missions, Leaderboard
├── templates/
│   ├── base.html
│   ├── components/            # Navbar, Footer, Toast, XP Celebration Modal
│   ├── core/                  # landing, features, about, search
│   ├── accounts/              # login, signup, profile, settings
│   ├── languages/             # catalog
│   ├── learning/              # dashboard, module_hub, tutor_world, bookmarks, history, modules/
│   └── gamification/          # achievements, leaderboard
└── static/
    ├── css/                   # tokens, base, animations, landing, app, guide, tutor_world
    ├── img/guide/             # Original Leo talking host frames
    ├── models/                # Xbot.glb rigged 3D character
    ├── vendor/                # Local three.min.js & GLTFLoader.js
    └── js/                    # core, animations, speech, guide, landing, modules, tutor_world_ui, three/
```

---

## Local Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/Dharaniudhaya/mylearns.git
   cd mylearns
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Generate a secure secret key and paste it into `DJANGO_SECRET_KEY` inside `.env`:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

4. **Apply migrations and seed curriculum content**

   ```bash
   python manage.py migrate
   python manage.py seed_mylearns
   ```

   > `seed_mylearns` populates only the 12 languages, 10 learning modules, lessons, badges, and daily missions. No default or demo user accounts are created—register your own account at `/account/signup/` (or run `python manage.py createsuperuser` for `/admin/`).

5. **Run the development server**

   ```bash
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000` in your browser.

---

## PostgreSQL Deployment

Set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and the `DB_*` variables listed in `.env.example` (and uncomment `psycopg2-binary` and `gunicorn` in `requirements.txt`). When `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` is strictly required and secure cookie/header defaults are enabled automatically.

---

## Security Notes

- `.env` and `db.sqlite3` are excluded via `.gitignore`.
- No hardcoded secret keys, API tokens, or demo credentials exist in source control.
- Real Django session authentication, CSRF protection, and password validators are active across all authenticated views and API endpoints.

---

## Author

**Dharani Udhaya**
- GitHub: [@Dharaniudhaya](https://github.com/Dharaniudhaya)
- LinkedIn: [linkedin.com/in/dharani-udhaya](https://www.linkedin.com/in/dharani-udhaya/)

---

## License

MIT License — feel free to learn from and build upon this project.
