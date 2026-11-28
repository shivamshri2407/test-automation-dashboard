import "./Navbar.css";
import { Link } from "react-router-dom";

export default function Navigation() {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to="/"> Test Automation Dashboard </Link>
      </div>

      <div className="nav-bar-links">
        <Link to="/"> Dashboard </Link>
        <Link to="/suites"> Test Suites </Link>
        <Link to="/flaky-tests">Flaky Tests </Link>
        <Link to="/junit-upload">Upload Results</Link>
      </div>
    </nav>
  );
}
