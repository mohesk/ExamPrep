import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { startExam, submitExam } from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { ExamResult, ExamStart } from "../types";

type Phase = "intro" | "taking" | "done";

export default function ExamPage() {
  const { subjectId } = useParams();
  const id = Number(subjectId);

  const [phase, setPhase] = useState<Phase>("intro");
  const [exam, setExam] = useState<ExamStart | null>(null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [result, setResult] = useState<ExamResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const handleStart = async () => {
    setBusy(true);
    setError("");
    try {
      const started = await startExam(id);
      setExam(started);
      setAnswers({});
      setPhase("taking");
    } catch (err) {
      setError(errorMessage(err, "Could not start the exam"));
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async () => {
    if (!exam) return;
    setBusy(true);
    setError("");
    try {
      const payload = exam.questions.map((q) => ({
        question_id: q.id,
        submitted_answer: answers[q.id] ?? "",
      }));
      const res = await submitExam(exam.session_id, payload);
      setResult(res);
      setPhase("done");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <div className="page-head">
        <h1>Exam</h1>
        <Link className="button" to={`/subjects/${id}`}>
          Back to dashboard
        </Link>
      </div>

      {error && <div className="error">{error}</div>}

      {phase === "intro" && (
        <section className="card">
          <p>
            This generates a 10-question exam across the subject's topics. You
            answer all of them, then submit once to see your score and the
            correct answers.
          </p>
          <button className="primary" onClick={handleStart} disabled={busy}>
            {busy ? "Generating exam…" : "Start exam"}
          </button>
        </section>
      )}

      {phase === "taking" && exam && (
        <section>
          {exam.questions.map((q, i) => (
            <div className="card question" key={q.id}>
              <h3>Question {i + 1}</h3>
              <p className="question-text">{q.question_text}</p>
              <textarea
                rows={3}
                value={answers[q.id] ?? ""}
                onChange={(e) =>
                  setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))
                }
                placeholder="Your answer…"
              />
            </div>
          ))}
          <button className="primary" onClick={handleSubmit} disabled={busy}>
            {busy ? "Submitting…" : "Submit exam"}
          </button>
        </section>
      )}

      {phase === "done" && result && (
        <section>
          <div className="card score">
            <h2>
              Score: {result.score} / {result.total}
            </h2>
          </div>
          {result.questions.map((q, i) => (
            <div
              className={`card question ${q.is_correct ? "correct-border" : "wrong-border"}`}
              key={q.question_id}
            >
              <h3>
                Question {i + 1} {q.is_correct ? "✓" : "✗"}
              </h3>
              <p className="question-text">{q.question_text}</p>
              <p className="small">
                Your answer: <strong>{q.submitted_answer || "(blank)"}</strong>
              </p>
              <p className="small">
                Correct answer: <strong>{q.correct_answer}</strong>
              </p>
              <details>
                <summary>Solution</summary>
                <ol>
                  {q.solution_steps.map((step, j) => (
                    <li key={j}>{step}</li>
                  ))}
                </ol>
              </details>
            </div>
          ))}
          <Link className="button" to={`/subjects/${id}`}>
            Back to dashboard
          </Link>
        </section>
      )}
    </div>
  );
}
