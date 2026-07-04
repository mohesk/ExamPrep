import api from "./client";
import type {
  AttemptResult,
  Dashboard,
  Difficulty,
  ExamResult,
  ExamStart,
  Level,
  Question,
  Solution,
  Subject,
  SubjectWithTopics,
  Topic,
} from "../types";

export interface SubjectInput {
  name: string;
  level: Level;
  description: string;
  exam_structure: string;
}

// ---- Auth ----
export async function login(password: string): Promise<string> {
  const { data } = await api.post<{ access_token: string }>("/login", { password });
  return data.access_token;
}

// ---- Subjects & Topics ----
export async function listSubjects(): Promise<SubjectWithTopics[]> {
  const { data } = await api.get<SubjectWithTopics[]>("/subjects");
  return data;
}

export async function createSubject(input: SubjectInput): Promise<Subject> {
  const { data } = await api.post<Subject>("/subjects", input);
  return data;
}

export async function updateSubject(id: number, input: SubjectInput): Promise<Subject> {
  const { data } = await api.put<Subject>(`/subjects/${id}`, input);
  return data;
}

export async function deleteSubject(id: number): Promise<void> {
  await api.delete(`/subjects/${id}`);
}

export async function createTopic(subjectId: number, name: string): Promise<Topic> {
  const { data } = await api.post<Topic>(`/subjects/${subjectId}/topics`, { name });
  return data;
}

export async function updateTopic(id: number, name: string): Promise<Topic> {
  const { data } = await api.put<Topic>(`/topics/${id}`, { name });
  return data;
}

export async function deleteTopic(id: number): Promise<void> {
  await api.delete(`/topics/${id}`);
}

// ---- Dashboard ----
export async function getDashboard(subjectId: number): Promise<Dashboard> {
  const { data } = await api.get<Dashboard>(`/subjects/${subjectId}/dashboard`);
  return data;
}

// ---- Practice ----
export async function generatePractice(
  subjectId: number,
  topicId: number,
  difficulty: Difficulty
): Promise<Question> {
  const { data } = await api.post<Question>(
    `/subjects/${subjectId}/topics/${topicId}/practice`,
    { difficulty }
  );
  return data;
}

export async function getSolution(questionId: number): Promise<Solution> {
  const { data } = await api.get<Solution>(`/questions/${questionId}/solution`);
  return data;
}

export async function submitAttempt(
  questionId: number,
  submittedAnswer: string
): Promise<AttemptResult> {
  const { data } = await api.post<AttemptResult>("/attempts", {
    question_id: questionId,
    submitted_answer: submittedAnswer,
  });
  return data;
}

// ---- Exam ----
export async function startExam(subjectId: number): Promise<ExamStart> {
  const { data } = await api.post<ExamStart>(`/subjects/${subjectId}/exam`);
  return data;
}

export async function submitExam(
  sessionId: number,
  answers: { question_id: number; submitted_answer: string }[]
): Promise<ExamResult> {
  const { data } = await api.post<ExamResult>(`/exam/${sessionId}/submit`, { answers });
  return data;
}
