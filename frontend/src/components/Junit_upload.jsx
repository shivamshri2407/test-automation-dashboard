import { useState } from "react";
import { Link } from "react-router-dom";
import "./Junit_upload.css";

function JUnitUpload() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [runIds, setRunIds] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    setFile(selectedFile);
    setMessage("");
    setError("");
    setRunIds([]);
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a JUnit XML file.");
      return;
    }

    if (!file.name.toLowerCase().endsWith(".xml")) {
      setError("Please select an XML file.");
      return;
    }

    setUploading(true);
    setMessage("");
    setError("");
    setRunIds([]);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/test-runs/upload-junit",
        {
          method: "POST",
          body: formData,
        },
      );

      const result = await response.json();

      if (!response.ok || result.error) {
        setError(result.error || result.message || "Upload failed.");
        return;
      }

      setMessage(result.message);
      setRunIds(result.run_ids || []);
    } catch (error) {
      setError("Unable to connect to the backend.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="junit-upload">
      <h1>Upload Test Results</h1>

      <div className="upload-container">
        <h2>JUnit XML Upload</h2>

        <p className="upload-description">
          Upload a JUnit XML test report to import test results into the
          dashboard.
        </p>

        <div className="file-section">
          <label htmlFor="junit-file">JUnit XML File</label>

          <input
            id="junit-file"
            type="file"
            accept=".xml"
            onChange={handleFileChange}
          />
        </div>

        {file && (
          <p className="selected-file">
            Selected file: <strong>{file.name}</strong>
          </p>
        )}

        <button
          className="upload-button"
          onClick={handleUpload}
          disabled={uploading}
        >
          {uploading ? "Uploading..." : "Upload Results"}
        </button>

        {message && (
          <div className="upload-success">
            <p>✓ {message}</p>

            {runIds.map((runId) => (
              <p key={runId}>
                Run ID: <strong>{runId}</strong>
              </p>
            ))}

            {runIds.length > 0 && (
              <Link className="view-run-link" to={`/runs/${runIds[0]}`}>
                View Run Details →
              </Link>
            )}
          </div>
        )}

        {error && <div className="upload-error">{error}</div>}
      </div>
    </div>
  );
}

export default JUnitUpload;
