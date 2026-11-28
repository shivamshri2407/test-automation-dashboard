import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import "./Run_Detail.css";
import StatusBadge from "./StatusBadge";

export default function Run_Detail() {
  const [runs, Setruns] = useState(null);
  const { id } = useParams();
  const navigate = useNavigate();
  useEffect(() => {
    fetch(`http://127.0.0.1:8000/test_runs/${id}`)
      .then((res) => res.json())
      .then((result) => {
        Setruns(result);
      });
  }, [id]);

  if (!runs) {
    return <h2> Loading run details .... </h2>;
  }
  return (
    <div className="run-detail">
      <button className="back-button" onClick={() => navigate("/")}>
        Back to Dashboard
      </button>
      <h1> Test Run Detail </h1>

      <div className="run-info">
        <p>
          <strong> Run ID </strong> {runs.id}
        </p>

        <p>
          <strong>Suite: </strong>
          {runs.suite_name}
        </p>

        <p>
          <strong> Triggered By </strong> {runs.triggered_by}
        </p>

        <p>
          <strong> Status </strong> <StatusBadge status={runs.status} />
        </p>

        <p>
          <strong> Started By </strong> {runs.started_at}
        </p>
      </div>

      <div className="run-info">
        <h2> Test Cases </h2>

        <table>
          <thead>
            <tr>
              <th> Name </th>
              <th> Status </th>
              <th> Duration </th>
              <th> Error </th>
            </tr>
          </thead>

          <tbody>
            {runs.test_cases.map((testCase) => (
              <tr key={testCase.id}>
                <td> {testCase.name} </td>
                <td> {testCase.status} </td>
                <td> {testCase.duration} </td>
                <td> {testCase.error} </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
