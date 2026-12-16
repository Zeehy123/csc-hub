import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import Ring from "../components/Ring";
import { greeting } from "../util";

export default function Dashboard() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [courses, setCourses] = useState(null);
  const [prog, setProg] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.courses(), api.progress()])
      .then(([c, p]) => {
        setCourses(c);
        setProg(p);
      })
      .catch((e) => setError(e.message));
  }, []);

  const totalTopics = courses?.reduce((a, c) => a + c.topic_count, 0) ?? 0;
  const doneTopics = courses?.reduce((a, c) => a + c.done_count, 0) ?? 0;

  return (
    <>
      <section className="page-head">
        <p className="eyebrow">{user.level || "400L"} · Computer Science</p>
        <h1>
          {greeting()}, <em>{user.username}</em>
        </h1>
        <p className="muted">
          Pick a course, read a topic, then test yourself.
        </p>
      </section>

      {error && <p className="error">{error}</p>}

      <section className="stats">
        <div className="stat">
          <b>
            {doneTopics}
            <small>/{totalTopics}</small>
          </b>
          <span>topics completed</span>
        </div>
        <div className="stat">
          <b>{prog?.totals.attempts ?? 0}</b>
          <span>practice sessions</span>
        </div>
        <div className="stat">
          <b>
            {prog?.totals.avg_percent != null
              ? `${prog.totals.avg_percent}%`
              : "–"}
          </b>
          <span>average score</span>
        </div>
      </section>

      {prog?.weak_topics?.length > 0 && (
        <section className="callout">
          <b>🎯 Needs revision:</b>
          {prog.weak_topics.slice(0, 3).map((w) => (
            <Link
              key={w.topic_id}
              to={`/practice?course=${w.course_slug}&topic=${w.topic_id}`}
              className="pill warn"
            >
              {w.course_code}: {w.topic_title} ({w.percent}%)
            </Link>
          ))}
        </section>
      )}

      <Link to="/materials" className="cta">
        <span>🎇</span>
        <div>
          <b>Got notes, slides or a link you don’t fully understand?</b>
          <small>
            Add it and the AI will explain it, list the key terms, and write
            practice questions from it.
          </small>
        </div>
        <i>Add material →</i>
      </Link>

      <h2 className="section-title">Your courses</h2>
      {!courses && !error && <p className="muted">Loading courses…</p>}
      <section className="course-grid">
        {courses?.map((c) => {
          const pct = c.topic_count
            ? Math.round((100 * c.done_count) / c.topic_count)
            : 0;
          return (
            <article
              key={c.id}
              className="course-card"
              style={{ "--c": c.color }}
              onClick={() => nav(`/course/${c.slug}`)}
            >
              <div className="course-top">
                <div>
                  <span className="code">{c.code}</span>
                  <h3>{c.title}</h3>
                </div>
                <Ring value={pct} color={c.color} />
              </div>
              <p className="muted small-text">{c.description}</p>
              <div className="meta">
                <span>{c.units} units</span>
                <span>{c.status === "C" ? "Core" : "Elective"}</span>
                <span>
                  {c.done_count}/{c.topic_count} topics
                </span>
              </div>
              {c.lecturers && <p className="lect">👩‍🏫 {c.lecturers}</p>}
              <div className="card-actions">
                <button className="btn small">Open course</button>
                <button
                  className="btn small ghost"
                  onClick={(e) => {
                    e.stopPropagation();
                    nav(`/practice?course=${c.slug}`);
                  }}
                >
                  Practice
                </button>
              </div>
            </article>
          );
        })}
      </section>
    </>
  );
}
