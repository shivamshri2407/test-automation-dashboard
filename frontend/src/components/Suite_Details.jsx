import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import "./Suite_Details.css";
import MetricCard from "./MetricCard";
import StatusBadge from "./StatusBadge";

export default function Suite_Details() {
  const [suite, SetSuite] = useState([]);
  const [tests, SetTest] = useState([]);
  const [trend, Settrend] = useState([]);
  const { id } = useParams();
  const navigate = useNavigate();
  useEffect(() => {
    fetch(`http://127.0.0.1:8000/test_suites/${id}/trends`)
      .then((res) => res.json())
      .then((result) => SetSuite(result));
  }, [id]);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/test_suites/${id}/runs`)
      .then((res) => res.json())
      .then((result) => SetTest(result));
  }, [id]);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/test_suites/${id}/pass_rate_trend`)
      .then((res) => res.json())
      .then((result) => Settrend(result));
  }, [id]);
  if (!suite) {
    return <h1> Test Not Found </h1>;
  }

  return (
    <div className="suite-details">
      <button className="suite-back-button" onClick={() => navigate("/suites")}>
        Back To Test Suite
      </button>
      <h1> {suite.suite_name} </h1>
      <div className="suite-metrics">
        <MetricCard title="Total Runs" value={suite.total_runs} />

        <MetricCard title="Passed Runs" value={suite.passed_runs} />

        <MetricCard title="Failed Runs" value={suite.failed_runs} />

        <MetricCard title="Pass Rate" value={`${suite.pass_rate}%`} />
      </div>

      <div className="suite-runs">
        <h2>Recent Runs</h2>

        <table>
          <thead>
            <tr>
              <th>Run ID</th>
              <th>Triggered By</th>
              <th>Status</th>
              <th>Started At</th>
            </tr>
          </thead>

          <tbody>
            {tests.map((run) => (
              <tr key={run.id}>
                <td>
                  <Link to={`/runs/${run.id}`}>{run.id}</Link>
                </td>

                <td>{run.triggered_by}</td>

                <td>
                  <StatusBadge status={run.status} />
                </td>

                <td>{run.started_at}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <h2>Pass Run Trend</h2>
        <table>
          <thead>
            <tr>
              <th> Date </th>
              <th> Total Runs </th>
              <th> Passed </th>
              <th> Failed </th>
              <th> Pass Rate </th>
            </tr>
          </thead>
          <tbody>
            {trend.map((run) => (
              <tr key={run.run_date}>
                <td>{new Date(run.run_date).toLocaleDateString()}</td>

                <td>{run.total_runs}</td>

                <td>{run.passed_runs}</td>

                <td>{run.failed_runs}</td>
                <td>{run.pass_rate}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
