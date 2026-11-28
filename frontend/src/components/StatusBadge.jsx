import "./StatusBadge.css";

export default function StatusBadge({ status }) {
  const normalizedstatus = status?.toLowerCase();

  let statusClass = "status-neutral";

  if (normalizedstatus === "passed") {
    statusClass = "status-passed";
  } else if (normalizedstatus === "failed") {
    statusClass = "status-failed";
  }
  return <span className={`status-badge ${statusClass}`}>{status}</span>;
}
