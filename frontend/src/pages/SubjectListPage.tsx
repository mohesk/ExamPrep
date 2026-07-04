import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listSubjects } from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { SubjectWithTopics } from "../types";

export default function SubjectListPage() {
  const [subjects, setSubjects] = useState<SubjectWithTopics[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    listSubjects()
      .then(setSubjects)
      .catch((err) => setError(errorMessage(err)));
  }, []);

  if (error) return <div className="error">{error}</div>;
  if (subjects === null) return <div className="muted">Loading…</div>;

  if (subjects.length === 0) {
    return (
      <div className="empty">
        <h2>No subjects yet</h2>
        <p className="muted">
          Add one in <Link to="/admin">Admin</Link> to get started.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h1>Subjects</h1>
      <div className="grid">
        {subjects.map((s) => (
          <Link key={s.id} to={`/subjects/${s.id}`} className="card subject-card">
            <h3>{s.name}</h3>
            <span className="badge">{s.level}</span>
            <p className="muted">
              {s.topics.length} topic{s.topics.length === 1 ? "" : "s"}
            </p>
          </Link>
        ))}
      </div>
    </div>
  );
}
