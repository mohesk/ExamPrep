import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import LoginPage from "./pages/LoginPage";
import SubjectListPage from "./pages/SubjectListPage";
import AdminPage from "./pages/AdminPage";
import DashboardPage from "./pages/DashboardPage";
import PracticePage from "./pages/PracticePage";
import ExamPage from "./pages/ExamPage";

function Protected({ element }: { element: ReactNode }) {
  return (
    <ProtectedRoute>
      <Layout>{element}</Layout>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<Protected element={<SubjectListPage />} />} />
      <Route path="/admin" element={<Protected element={<AdminPage />} />} />
      <Route
        path="/subjects/:subjectId"
        element={<Protected element={<DashboardPage />} />}
      />
      <Route
        path="/subjects/:subjectId/practice"
        element={<Protected element={<PracticePage />} />}
      />
      <Route
        path="/subjects/:subjectId/exam"
        element={<Protected element={<ExamPage />} />}
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
