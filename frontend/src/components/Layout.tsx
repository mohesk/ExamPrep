import { Link, useNavigate } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../auth/AuthContext";

export default function Layout({ children }: { children: ReactNode }) {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app">
      <header className="topbar">
        <Link to="/" className="brand">
          Leaving Cert Study
        </Link>
        <nav>
          <Link to="/">Subjects</Link>
          <Link to="/admin">Admin</Link>
          <button className="linklike" onClick={handleLogout}>
            Log out
          </button>
        </nav>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}
