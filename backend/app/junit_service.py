from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.model import TestSuite, TestRun, TestCase


def save_junit_results(db: Session, parsed_results):
    created_runs = []

    for suite_data in parsed_results:

        suite_name = suite_data["suite_name"]
        test_cases_data = suite_data["test_cases"]

        # Find existing test suite
        suite = (
            db.query(TestSuite)
            .filter(TestSuite.name == suite_name)
            .first()
        )

        # Create suite if it doesn't exist
        if suite is None:
            suite = TestSuite(
                name=suite_name,
                description="Imported from JUnit XML",
                created_at=datetime.utcnow()
            )

            db.add(suite)
            db.flush()

        # Determine overall run status
        statuses = [
            test_case["status"]
            for test_case in test_cases_data
        ]

        if "failed" in statuses:
            run_status = "failed"
        elif statuses and all(
            status == "skipped" for status in statuses
        ):
            run_status = "partial"
        else:
            run_status = "passed"

        # Calculate total execution time
        total_duration_ms = sum(
            test_case["duration_ms"]
            for test_case in test_cases_data
        )

        started_at = datetime.utcnow()

        finished_at = started_at + timedelta(
            milliseconds=total_duration_ms
        )

        # Create TestRun
        test_run = TestRun(
            test_suite_id=suite.id,
            triggered_by="junit_upload",
            started_at=started_at,
            finished_at=finished_at,
            status=run_status,
            git_commit_sha=None
        )

        db.add(test_run)
        db.flush()

        # Create TestCases
        for test_case_data in test_cases_data:

            test_case = TestCase(
                test_run_id=test_run.id,
                name=test_case_data["name"],
                status=test_case_data["status"],
                duration_ms=test_case_data["duration_ms"],
                error_message=test_case_data["error_message"],
                created_at=started_at
            )

            db.add(test_case)

        created_runs.append(test_run)

    # Save everything
    db.commit()

    return created_runs