# 🎓 CSC Hub

A study companion for final-year Computer Science students: course resources, personal notes, a community Q&A, and exam practice with multiple-choice, theory and scenario-based questions.

**Courses included:** CSC 405 Ethics & Legal Issues · INS 401 Project Management · CSC 437 Artificial Intelligence · CSC 427 Computational Science & Numerical Methods · CSC 413 Software Engineering

## Features

- **Courses → topics → resources**: slides, PDFs, videos, links and past questions on every topic. Course reps (the *contributor* role) add resources in the app.
- **My notes**: a private, autosaving notepad on every topic.
- **Community Q&A**: ask about confusing topics, answer, upvote, and the asker marks the best answer. A per-course feed shows unresolved questions.
- **Practice mode**: multiple choice (auto-graded, optional timer, explanations), theory (write, reveal the model answer and marking scheme, self-score) and scenario questions (a case with linked parts).
- **My materials + AI study assistant** *(new)*: students add their own notes (PDF, Word, PowerPoint, .txt/.md, a web link, or pasted text). The AI explains it at three levels (simple, detailed, exam-focused), lists key terms, answers questions about it, and writes **multiple-choice, theory and scenario questions** from it. Those questions plug straight into Practice mode.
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
cd backend
pip install -r requirements-dev.txt     # only needed for the PDF tests
python manage.py test tests
```

## The AI study assistant

Students open **My materials**, add a file/link/text, and then use five tabs: **Explain**, **Key terms**, **Ask**, **Practice questions** and **Source**.

**Choose the AI with one setting in `backend/.env`:**

| `AI_PROVIDER` | What you get | Cost |
|---|---|---|
| `mock` (default) | Works with no key. A simple demo that rearranges sentences from the material. Good for testing the app. | Free |
| `gemini` | Real explanations and questions. Create a key in Google AI Studio and set `GEMINI_API_KEY` (and `GEMINI_MODEL` if the default name is retired). | Free tier, with limits |
| `claude` | Real explanations and questions. Set `ANTHROPIC_API_KEY` (needs prepaid API credits). | Paid |

The app shows students a "Demo mode" banner while `mock` is active.

**How it works and what protects you**
- Only the **extracted text** is stored (never the uploaded file). Materials, AI output and generated questions are **private to the student** who added them, and generated questions only appear in that student's practice.
- Limits: 10 MB per file, 40 materials per student, 150,000 characters kept per material, and 40 AI requests plus 40 uploads per student per hour.
- Long materials are sampled (or matched to the student's question or focus) before being sent to the AI.
- Links are fetched server-side with protection against requests to internal addresses. YouTube and Google Drive/Docs links can't be read (the app tells students to paste a transcript or upload the file). Scanned PDFs have no text, so students are asked to paste it.
- Material is treated as untrusted: the AI is told never to follow instructions found inside it, and every generated question is validated (4 distinct options, one correct, sensible marks) before it is saved. Questions are labelled **AI-generated** and students are reminded to verify them.
- AI errors are logged on the server and shown to students as a friendly message, never as raw errors.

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
| GET, POST | `/api/materials/` | list yours / add (multipart upload, link or text) |
| GET, DELETE | `/api/materials/<id>/` | detail with cached AI output |
| POST | `/api/materials/<id>/insight/` | `{kind: summary\|explain\|key_terms, level?, refresh?}` |
| POST | `/api/materials/<id>/ask/` | `{question}` |
| POST | `/api/materials/<id>/generate/` | `{mcq, theory, scenario, difficulty, focus}` |
| GET | `/api/materials/<id>/questions/` | your generated questions with answers |
| POST | `/api/exams/attempts/` | `{course, kind, topic?, count, timed, source?: official\|mine\|all, material?}` |
| POST | `/api/exams/attempts/<id>/submit/` | grades and returns the full review |
| GET | `/api/exams/progress/` | totals, per-course, weak topics |

## Environment variables

**Backend**: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL` (Postgres, optional locally), `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, and for AI: `AI_PROVIDER`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `ANTHROPIC_API_KEY`, `CLAUDE_MODEL`
**Frontend**: `VITE_API_URL` (e.g. `http://127.0.0.1:8000/api`), read at *build* time.

## Deploy (free tier)

1. **Database:** create a free Postgres project (e.g. Neon) and copy the connection string.
2. **Backend (Render web service):** root directory `backend`; build `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py seed_courses && python manage.py seed_exams`; start `gunicorn config.wsgi`. Set `SECRET_KEY` (a long random string), `DEBUG=False`, `ALLOWED_HOSTS=<your-backend>.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://<your-backend>.onrender.com`, `DATABASE_URL`, and `CORS_ALLOWED_ORIGINS` (your frontend URL, https, no trailing slash). Create the admin once from the Render shell: `python manage.py createsuperuser`.
3. **Frontend (Render static site):** root `frontend`; build `npm install && npm run build`; publish `dist`; env `VITE_API_URL=https://<your-backend>.onrender.com/api`. Add a rewrite rule `/*` → `/index.html` (Rewrite) so page refreshes work. If you use Netlify or Cloudflare Pages instead, `frontend/public/_redirects` already handles this.

## Notes and limits

- Free hosting can't keep uploaded files (the disk is wiped on redeploy), which is why only extracted text is stored. Keep `AI_PROVIDER=mock` until you have a key, then add the key as a Render environment variable (never commit it).
- On the free Gemini tier every student shares one quota, so heavy use may hit limits. The per-student hourly cap helps, and the app shows a friendly "try again" message when the AI is unavailable.
- AI explanations and questions can be wrong. They are study aids, not a replacement for lecturers' notes.
- Free hosting sleeps when idle, so the first request after a quiet spell can take up to a minute (the login page tells users).
- Resources are links (Google Drive, YouTube, websites). Only share material you have permission to share.
- Theory and scenario answers are self-marked against the marking scheme. They are for revision, not official grading.
- Don't commit real `.env` files or database dumps.

## Ideas for next

Timed full mock exams across several courses · share a generated question set with classmates (with review) · OCR for scanned PDFs · email or SMS reminders · lecturer announcements · export notes to PDF.
