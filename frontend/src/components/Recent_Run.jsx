import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import "./Recent_Run.css";
import StatusBadge from "./StatusBadge";

export default function RecentRuns() {
  const [runs, Setruns] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/test_runs")
      .then((res) => res.json())
      .then((result) => Setruns(result));
  }, []);
  return (
    <div className="recent-runs">
      <h2> Recent Test Runs</h2>
      <table>
        <thead>
          <tr>
            <th> Run ID </th>
            <th> Suite Name </th>
            <th> Triggered </th>
            <th> Started </th>
            <th> Finished </th>
            <th> status </th>
            <th> git_commit_sha </th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run) => (
            <tr key={run.id}>
              <td>
                {" "}
                <Link to={`/runs/${run.id}`}>{run.id}</Link>{" "}
              </td>
              <td> {run.suite_name} </td>
              <td> {run.triggered_by} </td>
              <td> {run.started_at} </td>
              <td> {run.finished_at} </td>
              <td>
                {" "}
                <StatusBadge status={run.status} />{" "}
              </td>
              <td> {run.git_commit_sha} </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
