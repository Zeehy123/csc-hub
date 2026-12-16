import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth";

export default function Layout() {
  const { user, logout } = useAuth();
  return (
    <>
      <header className="nav">
        <Link to="/" className="logo">
          <span>🎡</span> CSC Hub
        </Link>
        <nav className="nav-links">
          <NavLink to="/" end>
            Courses
          </NavLink>
          <NavLink to="/materials">My materials</NavLink>
          <NavLink to="/practice">Practice</NavLink>
          <NavLink to="/progress">Progress</NavLink>
        </nav>
        <div className="nav-user">
          <span className="who">
            {user.username}
            {user.can_contribute && <em className="badge">{user.role}</em>}
          </span>
          <button className="btn small" onClick={logout}>
            Sign out
          </button>
        </div>
      </header>
      <main className="container">
        <Outlet />
      </main>
    </>
  );
}
