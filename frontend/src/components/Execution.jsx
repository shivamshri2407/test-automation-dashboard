import { useState, useEffect } from "react";
import "./Execution.css";

export default function Execution() {
  const [Exec, SetExec] = useState([]);
  useEffect(() => {
    fetch("http://127.0.0.1:8000/analytics/execution")
      .then((res) => res.json())
      .then((result) => SetExec(result));
  }, []);
  return (
    <div className="execution-time">
      <table>
        <thead>
          <tr>
            <th> Suite Name </th>
            <th> Execution Time </th>
          </tr>
        </thead>
        <tbody>
          {Exec.map((Res) => (
            <tr key={Res.suite_name}>
              <td> {Res.suite_name} </td>
              <td> {Res.average_duration_ms} </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
