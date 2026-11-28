import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import "./Test_Suites.css";

export default function Test_Suites() {
  const [suites, setSuites] = useState([]);
  useEffect(() => {
    fetch("http://127.0.0.1:8000/test_suites")
      .then((res) => res.json())
      .then((json) => setSuites(json));
  }, []);
  return (
    <div className="test-suites">
      <h1> Test Suites</h1>
      <div className="suites-container">
        {suites.map((suite) => (
          <div className="suite-card" key={suite.id}>
            <h2> {suite.name} </h2>
            <p>{suite.description || "No description"}</p>

            <Link className="suite-link" to={`/suites/${suite.id}/`}>
              View Suite →
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
