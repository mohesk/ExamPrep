import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getDashboard } from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { Dashboard } from "../types";

function ReadinessBar({ value }: { value: number | null }) {
  if (value === null) {
    return <span className="muted small">Not started</span>;
  }
  return (
    <div className="readiness">
      <div className="bar">
        <div className="bar-fill" style={{ width: `${value}%` }} />
      </div>
      <span className="small">{value}%</span>
    </div>
  );
}

export default function DashboardPage() {
  const { subjectId } = useParams();
  const id = Number(subjectId);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getDashboard(id)
      .then(setDashboard)
      .catch((err) => setError(errorMessage(err)));
  }, [id]);

  if (error) return <div className="error">{error}</div>;
  if (!dashboard) return <div className="muted">Loading…</div>;

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>{dashboard.name}</h1>
          <span className="badge">{dashboard.level}</span>
        </div>
        <div className="actions">
          <Link className="primary button" to={`/subjects/${id}/practice`}>
            Practice
          </Link>
          <Link className="button" to={`/subjects/${id}/exam`}>
            Take Exam
          </Link>
        </div>
      </div>

      {dashboard.description && (
        <section className="card">
          <h3>About this subject</h3>
          <p>{dashboard.description}</p>
          {dashboard.exam_structure && (
            <p className="muted">{dashboard.exam_structure}</p>
          )}
        </section>
      )}

      <h2>Topic readiness</h2>
      {dashboard.topics.length === 0 ? (
        <p className="muted">
          No topics yet — add some in <Link to="/admin">Admin</Link>.
        </p>
      ) : (
        <table className="topics-table">
          <tbody>
            {dashboard.topics.map((t) => (
              <tr key={t.id}>
                <td className="topic-name">{t.name}</td>
                <td className="topic-readiness">
                  <ReadinessBar value={t.readiness} />
                </td>
                <td className="muted small">
                  {t.attempts} attempt{t.attempts === 1 ? "" : "s"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
