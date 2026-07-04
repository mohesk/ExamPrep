import { FormEvent, useEffect, useState } from "react";
import {
  createSubject,
  createTopic,
  deleteSubject,
  deleteTopic,
  listSubjects,
  updateSubject,
  updateTopic,
  type SubjectInput,
} from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { Level, SubjectWithTopics } from "../types";

const LEVELS: Level[] = ["Higher", "Ordinary"];
const EMPTY: SubjectInput = {
  name: "",
  level: "Higher",
  description: "",
  exam_structure: "",
};

export default function AdminPage() {
  const [subjects, setSubjects] = useState<SubjectWithTopics[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const reload = async () => {
    try {
      setSubjects(await listSubjects());
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    reload();
  }, []);

  const run = async (fn: () => Promise<unknown>) => {
    setError("");
    try {
      await fn();
      await reload();
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  if (loading) return <div className="muted">Loading…</div>;

  return (
    <div>
      <h1>Admin</h1>
      {error && <div className="error">{error}</div>}

      <AddSubjectForm onCreate={(input) => run(() => createSubject(input))} />

      <h2>Subjects</h2>
      {subjects.length === 0 ? (
        <p className="muted">No subjects yet. Add one above.</p>
      ) : (
        subjects.map((s) => (
          <SubjectCard
            key={s.id}
            subject={s}
            onUpdate={(input) => run(() => updateSubject(s.id, input))}
            onDelete={() => run(() => deleteSubject(s.id))}
            onAddTopic={(name) => run(() => createTopic(s.id, name))}
            onRenameTopic={(tid, name) => run(() => updateTopic(tid, name))}
            onDeleteTopic={(tid) => run(() => deleteTopic(tid))}
          />
        ))
      )}
    </div>
  );
}

function AddSubjectForm({ onCreate }: { onCreate: (input: SubjectInput) => void }) {
  const [form, setForm] = useState<SubjectInput>(EMPTY);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (!form.name.trim()) return;
    onCreate(form);
    setForm(EMPTY);
  };

  return (
    <form className="card" onSubmit={submit}>
      <h3>Add subject</h3>
      <div className="form-grid">
        <input
          placeholder="Name"
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
        />
        <select
          value={form.level}
          onChange={(e) => setForm({ ...form, level: e.target.value as Level })}
        >
          {LEVELS.map((l) => (
            <option key={l} value={l}>
              {l}
            </option>
          ))}
        </select>
      </div>
      <textarea
        placeholder="Description"
        rows={2}
        value={form.description}
        onChange={(e) => setForm({ ...form, description: e.target.value })}
      />
      <textarea
        placeholder="Exam structure"
        rows={2}
        value={form.exam_structure}
        onChange={(e) => setForm({ ...form, exam_structure: e.target.value })}
      />
      <button className="primary" type="submit">
        Add subject
      </button>
    </form>
  );
}

interface SubjectCardProps {
  subject: SubjectWithTopics;
  onUpdate: (input: SubjectInput) => void;
  onDelete: () => void;
  onAddTopic: (name: string) => void;
  onRenameTopic: (topicId: number, name: string) => void;
  onDeleteTopic: (topicId: number) => void;
}

function SubjectCard({
  subject,
  onUpdate,
  onDelete,
  onAddTopic,
  onRenameTopic,
  onDeleteTopic,
}: SubjectCardProps) {
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<SubjectInput>({
    name: subject.name,
    level: subject.level as Level,
    description: subject.description,
    exam_structure: subject.exam_structure,
  });
  const [newTopic, setNewTopic] = useState("");

  return (
    <div className="card">
      {editing ? (
        <div>
          <div className="form-grid">
            <input
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
            <select
              value={form.level}
              onChange={(e) => setForm({ ...form, level: e.target.value as Level })}
            >
              {LEVELS.map((l) => (
                <option key={l} value={l}>
                  {l}
                </option>
              ))}
            </select>
          </div>
          <textarea
            rows={2}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
          <textarea
            rows={2}
            value={form.exam_structure}
            onChange={(e) => setForm({ ...form, exam_structure: e.target.value })}
          />
          <div className="row">
            <button
              className="primary"
              onClick={() => {
                onUpdate(form);
                setEditing(false);
              }}
            >
              Save
            </button>
            <button className="button" onClick={() => setEditing(false)}>
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div className="row space-between">
          <div>
            <h3>
              {subject.name} <span className="badge">{subject.level}</span>
            </h3>
            {subject.description && <p className="muted">{subject.description}</p>}
          </div>
          <div className="row">
            <button className="button" onClick={() => setEditing(true)}>
              Edit
            </button>
            <button className="danger" onClick={onDelete}>
              Delete
            </button>
          </div>
        </div>
      )}

      <div className="topics">
        <h4>Topics</h4>
        {subject.topics.length === 0 && (
          <p className="muted small">No topics yet.</p>
        )}
        {subject.topics.map((t) => (
          <TopicRow
            key={t.id}
            name={t.name}
            onRename={(name) => onRenameTopic(t.id, name)}
            onDelete={() => onDeleteTopic(t.id)}
          />
        ))}
        <div className="row">
          <input
            placeholder="New topic name"
            value={newTopic}
            onChange={(e) => setNewTopic(e.target.value)}
          />
          <button
            className="button"
            onClick={() => {
              if (!newTopic.trim()) return;
              onAddTopic(newTopic.trim());
              setNewTopic("");
            }}
          >
            Add topic
          </button>
        </div>
      </div>
    </div>
  );
}

function TopicRow({
  name,
  onRename,
  onDelete,
}: {
  name: string;
  onRename: (name: string) => void;
  onDelete: () => void;
}) {
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState(name);

  return (
    <div className="row space-between topic-row">
      {editing ? (
        <>
          <input value={value} onChange={(e) => setValue(e.target.value)} />
          <div className="row">
            <button
              className="button"
              onClick={() => {
                onRename(value.trim());
                setEditing(false);
              }}
            >
              Save
            </button>
            <button className="button" onClick={() => setEditing(false)}>
              Cancel
            </button>
          </div>
        </>
      ) : (
        <>
          <span>{name}</span>
          <div className="row">
            <button className="linklike" onClick={() => setEditing(true)}>
              Edit
            </button>
            <button className="linklike danger" onClick={onDelete}>
              Delete
            </button>
          </div>
        </>
      )}
    </div>
  );
}
