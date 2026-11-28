import { useState, useEffect } from "react";
import MetricCard from "../src/components/MetricCard";
import "../src/components/MetricCard.css";
import RecentRuns from "../src/components/Recent_Run";
import { useNavigate, Link } from "react-router-dom";
import Execution from "../src/components/Execution";
import PassRateTrend from "../src/components/PassTrend";

export default function Dashboard() {
  const [data, SetData] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetch("http://127.0.0.1:8000/analytics/dashboard")
      .then((response) => response.json())
      .then((result) => SetData(result));
  }, []);

  if (!data) {
    return <h2>Loading Dashboard ....</h2>;
  }
  return (
    <div className="dashboard">
      <h1>Automation Dashboard</h1>
      <div className="metrics-container">
        <MetricCard title="Total Runs" value={data.total_runs} />

        <MetricCard title="Passed Runs" value={data.passed_runs} />

        <MetricCard title="Failed Runs" value={data.failed_runs} />

        <MetricCard title="Total Test Cases" value={data.total_test_cases} />

        <MetricCard
          title="Average Exceution Time (ms)"
          value={data.average_execution_time_ms}
        />

        <MetricCard title="Flaky Rate" value={data.flaky_tests} />
      </div>

      <div className="quick-navigation">
        <h2>Quick Navigation</h2>
        <div className="navigation-cards" />

        <div className="navigation-card">
          <h3> Test Suites </h3>
          <p>View and analyze all test suites.</p>
          <Link to="/suites">View Test Suites →</Link>
        </div>

        <div className="navigation-card">
          <h3>Flaky Tests</h3>
          <p>Investigate tests that pass and fail across runs.</p>

          <Link to="/flaky-tests">View Flaky Tests →</Link>
        </div>
      </div>
      <PassRateTrend />
      <Execution />
      <RecentRuns />
    </div>
  );
}
