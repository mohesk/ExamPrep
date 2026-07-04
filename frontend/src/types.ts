export type Level = "Higher" | "Ordinary";
export type Difficulty = "easy" | "medium" | "hard";

export interface Subject {
  id: number;
  name: string;
  level: string;
  description: string;
  exam_structure: string;
}

export interface Topic {
  id: number;
  subject_id: number;
  name: string;
}

export interface SubjectWithTopics extends Subject {
  topics: Topic[];
}

export interface DashboardTopic {
  id: number;
  name: string;
  readiness: number | null;
  attempts: number;
}

export interface Dashboard {
  id: number;
  name: string;
  level: string;
  description: string;
  exam_structure: string;
  topics: DashboardTopic[];
}

export interface Question {
  id: number;
  topic_id: number;
  source: string;
  difficulty: string;
  question_text: string;
}

export interface Solution {
  question_id: number;
  correct_answer: string;
  solution_steps: string[];
}

export interface AttemptResult {
  id: number;
  question_id: number;
  is_correct: boolean;
  correct_answer: string;
}

export interface ExamStart {
  session_id: number;
  subject_id: number;
  total: number;
  questions: Question[];
}

export interface ExamResultQuestion {
  question_id: number;
  question_text: string;
  submitted_answer: string;
  correct_answer: string;
  is_correct: boolean;
  solution_steps: string[];
}

export interface ExamResult {
  session_id: number;
  score: number;
  total: number;
  questions: ExamResultQuestion[];
}
