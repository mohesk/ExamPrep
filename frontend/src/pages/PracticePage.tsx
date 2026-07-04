import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  generatePractice,
  getDashboard,
  getSolution,
  submitAttempt,
} from "../api/endpoints";
import { errorMessage } from "../api/client";
import type {
  AttemptResult,
  Dashboard,
  Difficulty,
  Question,
  Solution,
} from "../types";

const DIFFICULTIES: Difficulty[] = ["easy", "medium", "hard"];

export default function PracticePage() {
  const { subjectId } = useParams();
  const id = Number(subjectId);

  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [topicId, setTopicId] = useState<number | "">("");
  const [difficulty, setDifficulty] = useState<Difficulty>("medium");

  const [question, setQuestion] = useState<Question | null>(null);
  const [answer, setAnswer] = useState("");
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [solution, setSolution] = useState<Solution | null>(null);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getDashboard(id)
      .then((d) => {
        setDashboard(d);
        if (d.topics.length > 0) setTopicId(d.topics[0].id);
      })
      .catch((err) => setError(errorMessage(err)));
  }, [id]);

  const resetQuestionState = () => {
    setQuestion(null);
    setAnswer("");
    setResult(null);
    setSolution(null);
  };

  const handleGenerate = async () => {
    if (topicId === "") return;
    setBusy(true);
    setError("");
    resetQuestionState();
    try {
      const q = await generatePractice(id, topicId, difficulty);
      setQuestion(q);
    } catch (err) {
      setError(errorMessage(err, "Could not generate a question"));
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async () => {
    if (!question) return;
    setBusy(true);
    setError("");
    try {
      setResult(await submitAttempt(question.id, answer));
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const handleReveal = async () => {
    if (!question) return;
    try {
      setSolution(await getSolution(question.id));
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  if (error && !dashboard) return <div className="error">{error}</div>;
  if (!dashboard) return <div className="muted">Loading…</div>;

  return (
    <div>
      <div className="page-head">
        <h1>Practice — {dashboard.name}</h1>
        <Link className="button" to={`/subjects/${id}`}>
          Back to dashboard
        </Link>
      </div>

      {dashboard.topics.length === 0 ? (
        <p className="muted">
          No topics yet — add some in <Link to="/admin">Admin</Link>.
        </p>
      ) : (
        <section className="card controls">
          <label>
            Topic
            <select
              value={topicId}
              onChange={(e) => setTopicId(Number(e.target.value))}
            >
              {dashboard.topics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Difficulty
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value as Difficulty)}
            >
              {DIFFICULTIES.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </label>
          <button className="primary" onClick={handleGenerate} disabled={busy}>
            {busy && !question ? "Generating…" : "New question"}
          </button>
        </section>
      )}

      {error && dashboard && <div className="error">{error}</div>}

      {question && (
        <section className="card question">
          <h3>Question</h3>
          <p className="question-text">{question.question_text}</p>

          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Your answer…"
            rows={3}
            disabled={!!result}
          />

          <div className="row">
            {!result && (
              <button className="primary" onClick={handleSubmit} disabled={busy}>
                Submit answer
              </button>
            )}
            <button className="button" onClick={handleReveal} disabled={!!solution}>
              Solution
            </button>
          </div>

          {result && (
            <div className={result.is_correct ? "verdict correct" : "verdict wrong"}>
              {result.is_correct ? "✓ Correct!" : "✗ Not quite."}
              <div className="small">
                Correct answer: <strong>{result.correct_answer}</strong>
              </div>
            </div>
          )}

          {solution && (
            <div className="solution">
              <h4>Step-by-step solution</h4>
              <ol>
                {solution.solution_steps.map((step, i) => (
                  <li key={i}>{step}</li>
                ))}
              </ol>
            </div>
          )}

          {result && (
            <button className="primary" onClick={handleGenerate} disabled={busy}>
              Next question
            </button>
          )}
        </section>
      )}
    </div>
  );
}
