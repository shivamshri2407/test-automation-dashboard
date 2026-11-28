import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import "./History.css";
import StatusBadge from "./StatusBadge";

export default function History() {
  const [history, SetHistory] = useState([]);
  const { name } = useParams();
  const navigate = useNavigate();

  useEffect(() => {
    fetch(
      `http://127.0.0.1:8000/test_cases/${encodeURIComponent(name)}/history`,
    )
      .then((res) => res.json())
      .then((result) => SetHistory(result));
  }, [name]);

  return (
    <div className="test-case-history">
      <button
        className="history-back-button"
        onClick={() => navigate("/flaky-tests")}
      >
        ← Back to Flaky Tests
      </button>
      <h1>Test Case History</h1>
      <div className="test-case-info">
        <h2>{name}</h2>
        <p>Complete execution history for this test case.</p>
      </div>

      <div className="history-container">
        <h2>Execution History</h2>

        {history.length === 0 ? (
          <p>No history found for this test case.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Run ID</th>
                <th>Suite</th>
                <th>Status</th>
                <th>Duration</th>
                <th>Started At</th>
                <th>Error</th>
              </tr>
            </thead>

            <tbody>
              {history.map((item) => (
                <tr key={`${item.run_id}-${item.started_at}`}>
                  <td>{item.run_id}</td>
                  <td>{item.suite_name}</td>
                  <td>
                    <StatusBadge status={item.status} />
                  </td>
                  <td>{item.duration_ms} ms</td>
                  <td>{new Date(item.started_at).toLocaleString()}</td>
                  <td>{item.error_message || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
