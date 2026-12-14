# 🎓 CSC Hub

A study companion for final-year Computer Science students: course resources, personal notes, a community Q&A, and exam practice with multiple-choice, theory and scenario-based questions.

**Courses included:** CSC 405 Ethics & Legal Issues · INS 401 Project Management · CSC 437 Artificial Intelligence · CSC 427 Computational Science & Numerical Methods · CSC 413 Software Engineering

## Features

- **Courses → topics → resources**: slides, PDFs, videos, links and past questions on every topic. Course reps (the *contributor* role) add resources in the app.
- **My notes**: a private, autosaving notepad on every topic.
- **Community Q&A**: ask about confusing topics, answer, upvote, and the asker marks the best answer. A per-course feed shows unresolved questions.
- **Practice mode**: multiple choice (auto-graded, optional timer, explanations), theory (write, reveal the model answer and marking scheme, self-score) and scenario questions (a case with linked parts).
- **Progress**: topics completed, average score per course, weak topics to revise, and session history.
- **Roles and privacy**: JWT login, students cannot give themselves a role, notes and attempts are private, and model answers are only revealed for questions you've been given.

## Stack

Django REST Framework + SimpleJWT · React (Vite) · SQLite locally, Postgres in production · plain CSS.

## Run it locally

**Backend**
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate     Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_courses      # the 5 courses + draft topics
python manage.py seed_exams        # sample MCQ / theory / scenario questions
python manage.py createsuperuser   # your admin account
python manage.py runserver
```

**Frontend** (new terminal)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open http://localhost:5173 and register. Admin panel: http://127.0.0.1:8000/admin

**Tests**
```bash
cd backend && python manage.py test tests
```

## Adding your real content

The topics and questions that come with the project are **drafts and samples**. Replace them with your lecturers' real outlines and past questions.

| To do this | Go to |
|---|---|
| Edit a course or its topics | Admin → Courses |
| Add resources (also possible inside the app) | Admin → Resources, or the topic page as a contributor |
| Add MCQs | Admin → Exam items → Add. Kind *Multiple choice*, add 4 choices and tick the correct one. Fill in *Explanation* |
| Add theory questions | Exam items, Kind *Theory*, set marks, *Model answer* and *Marking scheme* |
| Add a scenario | Admin → Scenarios (the case), then Exam items with Kind *Scenario part* linked to it |
| Make someone a course rep | Admin → Users → set **Role** to *Contributor* |
| Remove a bad question or answer | Admin → Questions (or the Delete link, for admins) |

`seed_courses` is safe to re-run: it won't overwrite topic titles you've edited. To add more courses (e.g. electives), add entries to `backend/courses/seed_data.py`.

## API overview

| Method | Endpoint | Notes |
|---|---|---|
| POST | `/api/auth/register/` · `/login/` · `/refresh/` | |
| GET | `/api/auth/me/` | includes `role` and `can_contribute` |
| GET | `/api/courses/` · `/api/courses/<slug>/` | with per-user progress |
| GET | `/api/topics/<id>/` | resources, your note, completion |
| PUT | `/api/topics/<id>/note/` | autosave |
| POST | `/api/topics/<id>/complete/` | toggle |
| POST | `/api/topics/<id>/resources/` | contributors/admins only |
| GET, POST | `/api/topics/<id>/questions/` | Q&A |
| GET | `/api/courses/<slug>/questions/?unanswered=1` | course feed |
| POST | `/api/questions/<id>/answers/` · `/api/answers/<id>/vote/` · `/accept/` | |
| POST | `/api/exams/attempts/` | `{course, kind, topic?, count, timed}` |
| POST | `/api/exams/attempts/<id>/submit/` | grades and returns the full review |
| GET | `/api/exams/progress/` | totals, per-course, weak topics |

## Environment variables

**Backend**: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL` (Postgres, optional locally), `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`
**Frontend**: `VITE_API_URL` (e.g. `http://127.0.0.1:8000/api`), read at *build* time.

## Deploy (free tier)

1. **Database:** create a free Postgres project (e.g. Neon) and copy the connection string.
2. **Backend (Render web service):** root directory `backend`; build `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py seed_courses && python manage.py seed_exams`; start `gunicorn config.wsgi`. Set `SECRET_KEY` (a long random string), `DEBUG=False`, `ALLOWED_HOSTS=<your-backend>.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://<your-backend>.onrender.com`, `DATABASE_URL`, and `CORS_ALLOWED_ORIGINS` (your frontend URL, https, no trailing slash). Create the admin once from the Render shell: `python manage.py createsuperuser`.
3. **Frontend (Render static site):** root `frontend`; build `npm install && npm run build`; publish `dist`; env `VITE_API_URL=https://<your-backend>.onrender.com/api`. Add a rewrite rule `/*` → `/index.html` (Rewrite) so page refreshes work. If you use Netlify or Cloudflare Pages instead, `frontend/public/_redirects` already handles this.

## Notes and limits

- Free hosting sleeps when idle, so the first request after a quiet spell can take up to a minute (the login page tells users).
- Resources are links (Google Drive, YouTube, websites). Only share material you have permission to share.
- Theory and scenario answers are self-marked against the marking scheme. They are for revision, not official grading.
- Don't commit real `.env` files or database dumps.

## Ideas for next

Timed full mock exams across several courses · file uploads for resources · email or SMS reminders · lecturer announcements · export notes to PDF.
