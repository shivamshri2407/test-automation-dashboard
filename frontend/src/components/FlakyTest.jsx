import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import "./FlakyTest.css";

function FlakyTest() {
  const [flakyTests, setFlakyTests] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/analytics/flaky-tests")
      .then((res) => res.json())
      .then((result) => {
        setFlakyTests(result);
      });
  }, []);

  return (
    <div className="flaky-tests">
      <h1>Flaky Tests</h1>

      <div className="flaky-tests-container">
        <h2>Detected Flaky Tests</h2>

        {flakyTests.length === 0 ? (
          <p>No flaky tests found.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Test Name</th>
                <th>Total Runs</th>
                <th>Passed</th>
                <th>Failed</th>
              </tr>
            </thead>

            <tbody>
              {flakyTests.map((test) => (
                <tr key={test.name}>
                  <td>
                    <Link to={`/test-cases/${encodeURIComponent(test.name)}`}>
                      {test.name}
                    </Link>
                  </td>
                  <td>{test.total_runs}</td>
                  <td>{test.passed_runs}</td>
                  <td>{test.failed_runs}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default FlakyTest;
