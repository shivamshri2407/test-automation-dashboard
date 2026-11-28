from app.database import SessionLocal
from app.junit_parser import parse_junit_xml
from app.junit_service import save_junit_results


db = SessionLocal()

try:
    parsed_results = parse_junit_xml("sample_results.xml")

    runs = save_junit_results(
        db,
        parsed_results
    )

    for run in runs:
        print("--------------------------------")
        print("JUnit import successful")
        print("Run ID:", run.id)
        print("Status:", run.status)
        print("Suite ID:", run.test_suite_id)
        print("--------------------------------")

finally:
    db.close()