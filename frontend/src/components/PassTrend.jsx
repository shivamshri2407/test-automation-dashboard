import { useEffect, useState } from "react";
import "./PassRateTrend.css";

export default function PassRateTrend() {
  const [trend, setTrend] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/analytics/pass-rate-trend")
      .then((res) => res.json())
      .then((result) => {
        setTrend(result);
      });
  }, []);

  return (
    <div className="pass-rate-trend">
      <h2>Pass Rate Trend</h2>

      {trend.length === 0 ? (
        <p>No trend data available.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Total Runs</th>
              <th>Passed</th>
              <th>Failed</th>
              <th>Pass Rate</th>
            </tr>
          </thead>

          <tbody>
            {trend.map((item) => (
              <tr key={item.run_date}>
                <td>{new Date(item.run_date).toLocaleDateString()}</td>

                <td>{item.total_runs}</td>

                <td>{item.passed_runs}</td>

                <td>{item.failed_runs}</td>

                <td>{item.pass_rate}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
