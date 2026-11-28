from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import String, func, Integer

from app.junit_parser import parse_junit_xml
from app.junit_service import save_junit_results

from app.database import get_db
from app.model import TestSuite, TestRun, TestCase
from app.schemas import (
    TestRunCreate,
    TestRunResponse,
    TestCaseResponse,
    TestRunDetailResponse,
    TestSuiteResponse,
    TestSuiteTrendResponse,
    TestSuiteDetail,
    TestRunTrendResponse,
    FlakyTestResponse,
    ExecutionTimeResponse,
    TestCaseHistoryResponse,
    DashboardSummaryResponse,
    DashboardPassRateTrendResponse
)

from app.database import get_db
from sqlalchemy import func, case, cast, Date

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
) 

@app.get("/test-db")
async def test_db(db: Session = Depends(get_db)):
    return {
        "message": "Database session created successfully"
    }

@app.post("/test-runs")
async def create_test_run(test_run_data: TestRunCreate, db: Session = Depends(get_db)):
    # 1. Find the test suite
    suite = db.query(TestSuite).filter(TestSuite.name == test_run_data.suite_name).first()

    # 2. Create the suite if it doesn't exist
    if not suite:
        suite = TestSuite(name=test_run_data.suite_name)
        db.add(suite)
        db.commit()
        db.refresh(suite)

    # 3. Create the test run
    test_run = TestRun(
        test_suite_id = suite.id,
        triggered_by = test_run_data.triggered_by,
        started_at = test_run_data.started_at,
        finished_at = test_run_data.finished_at,
        status = test_run_data.status,
        git_commit_sha = test_run_data.git_commit_sha
    )

    db.add(test_run)
    db.commit()
    db.refresh(test_run)

    # 4. Create test cases
    for case_data in test_run_data.test_cases:
        test_case = TestCase(
            test_run_id = test_run.id,
            name = case_data.name,
            status = case_data.status,
            duration_ms = case_data.duration_ms,
            error_message = case_data.error_message
        )

        db.add(test_case)

    db.commit()


    return {
        "message": "Test run created successfully",
        "test_run_id": test_run.id,
        "test_suite": suite.name,
        "test_cases_count": len(test_run_data.test_cases)
    }

@app.get("/test_runs", response_model=list[TestRunResponse])
async def get_test_runs(db: Session = Depends(get_db)):
    test_runs = db.query(TestRun).all()

    result = []

    for test_run in test_runs:
        result.append(
            TestRunResponse(
                id = test_run.id,
                suite_name = test_run.test_suite.name,
                triggered_by = test_run.triggered_by,
                started_at = test_run.started_at,
                finished_at = test_run.finished_at,
                status = test_run.status,
                git_commit_sha = test_run.git_commit_sha
            )
        )

    return result

@app.get("/test_runs/{test_id}", response_model=TestRunDetailResponse)
async def get_test_runs_by_id(test_id: int, db: Session = Depends(get_db)):
    test_run = db.query(TestRun).filter(TestRun.id == test_id).first()

    if not test_run:
            raise HTTPException(
                status_code=404,
                detail="Test run not found"
            )

    return TestRunDetailResponse(
        id=test_run.id,
        suite_name=test_run.test_suite.name,
        triggered_by=test_run.triggered_by,
        started_at=test_run.started_at,
        finished_at=test_run.finished_at,
        status=test_run.status,
        git_commit_sha=test_run.git_commit_sha,
        test_cases=[
            TestCaseResponse(
                id=test_case.id,
                name=test_case.name,
                status=test_case.status,
                duration_ms=test_case.duration_ms,
                error_message=test_case.error_message
            )
            for test_case in test_run.test_cases
        ]
    )

@app.get("/test_suites", response_model=list[TestSuiteResponse])
async def get_test_suite_run(db: Session = Depends(get_db)):
    test_suite = db.query(TestSuite).all()

    result = []

    for test in test_suite:
          result.append(
               TestSuiteResponse(
                    id = test.id,
                    name = test.name,
                    description = test.description,
                    created_at = test.created_at
               )
          )
    return result

@app.get("/test_suites/{suite_id}/trends", response_model=TestSuiteTrendResponse)
async def get_testsuite_trends(suite_id: int, db: Session = Depends(get_db)):

    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()
    if not suite:
                raise HTTPException(
                    status_code=404,
                    detail="Test Suite not found"
                )
    passed = 0
    failed = 0
    total_run = len(suite.test_runs)

    for test in suite.test_runs:
        if test.status.lower() == "passed":
            passed += 1
        elif test.status.lower() == "failed":
            failed += 1

    rate = (passed / total_run) * 100 if total_run > 0 else 0

    return (
        TestSuiteTrendResponse(
            suite_name= suite.name,
            total_runs=total_run,
            passed_runs=passed,
            failed_runs=failed,
            pass_rate=rate
        )
    )

@app.get("/test_suites/{suite_id}/runs", response_model=list[TestSuiteDetail])
async def get_testdetail_suite(suite_id: int, db: Session = Depends(get_db)):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()

    if not suite:             
        raise HTTPException(
                status_code=404,
                detail="Test run not found"
                )

    runs = ( db.query(TestRun).filter(TestRun.test_suite_id == suite_id).order_by(TestRun.started_at.desc()).all())
    result = []

    for run in runs:
         result.append(
              TestSuiteDetail(
                   id = run.id,
                   triggered_by=run.triggered_by,
                   status=run.status,
                   started_at=run.started_at
              )
         )

    return result
     

@app.get("/test_suites/{suite_id}/pass_rate_trend", response_model=list[TestRunTrendResponse])
async def get_passrate_trend(suite_id: int, db: Session = Depends(get_db)):
    suite = db.query(TestSuite).filter(TestSuite.id == suite_id).first()

    if not suite:             
        raise HTTPException(
            status_code=404,
            detail="Test run not found"
            )

    results = (
        db.query(
            func.date(TestRun.started_at).label("run_date"),
            func.count(TestRun.id).label("total_runs"),
            func.sum(
                case(
                    (func.lower(TestRun.status) == "passed", 1),
                    else_=0
                )
            ).label("passed_runs"),
            func.sum(
                case(
                    (func.lower(TestRun.status) == "failed", 1),
                    else_=0
                )
            ).label("failed_runs")
        )
        .filter(TestRun.test_suite_id == suite_id)
        .group_by(func.date(TestRun.started_at))
        .order_by(func.date(TestRun.started_at))
        .all()
    )

    trend_data = []

    for row in results:
        pass_rate = (
            (row.passed_runs / row.total_runs) * 100
            if row.total_runs > 0
            else 0
        )

        trend_data.append(
            TestRunTrendResponse(
                run_date=row.run_date,
                total_runs=row.total_runs,
                passed_runs=row.passed_runs,
                failed_runs=row.failed_runs,
                pass_rate=round(pass_rate, 2)
            )
        )

    return trend_data

@app.get("/analytics/flaky-tests", response_model=list[FlakyTestResponse])
async def get_flakytest(db: Session = Depends(get_db)):

    result = (
        db.query(
            TestCase.name.label("name"),
            func.count(TestCase.id).label("total_runs"),

            func.sum(
                case(
                    (func.lower(TestCase.status) == "passed", 1),
                    else_=0
                )
            ).label("passed_runs"),

            func.sum(
                case(
                    (func.lower(TestCase.status) == "failed", 1),
                    else_=0
                )
            ).label("failed_runs"),
        )
        .group_by(TestCase.name)
        .having(
            func.sum(
                case(
                    (func.lower(TestCase.status) == "passed", 1),
                    else_=0
                )
            ) > 0,

            func.sum(
                case(
                    (func.lower(TestCase.status) == "failed", 1),
                    else_=0
                )
            ) > 0
        )
        .all()
    )

    trend_data = []

    for row in result:
        trend_data.append(
            FlakyTestResponse(
                name=row.name,
                total_runs=row.total_runs,
                passed_runs=row.passed_runs,
                failed_runs=row.failed_runs
            )
        )

    return trend_data

@app.get("/analytics/execution", response_model=list[ExecutionTimeResponse])
async def get_execution_time(db: Session = Depends(get_db)):
    result = (db.query(
        TestSuite.name.label("suite_name"),
        func.avg(TestCase.duration_ms).label("average_duration_ms")
    )
    .join(TestRun, TestRun.test_suite_id == TestSuite.id)
    .join(TestCase, TestCase.test_run_id == TestRun.id)
    .group_by(TestSuite.name)
    .all()
    )

    execution_data = []

    for row in result:
        execution_data.append(
            ExecutionTimeResponse(
                suite_name=row.suite_name,
                average_duration_ms=round(row.average_duration_ms, 2)
            )
        )

    return execution_data

@app.get("/test_cases/{name}/history", response_model=list[TestCaseHistoryResponse])
async def get_testcase_history(name: str, db: Session = Depends(get_db)):
    result = (
        db.query(
            TestCase.name.label("test_case_name"),
            TestRun.id.label("run_id"),
            TestSuite.name.label("suite_name"),
            TestCase.status,
            TestCase.duration_ms,
            TestRun.started_at,
            TestCase.error_message
            )
            .join(TestRun, TestCase.test_run_id == TestRun.id)
            .join(TestSuite, TestRun.test_suite_id == TestSuite.id)
            .filter(TestCase.name == name)
            .order_by(TestRun.started_at)
            .all()
    )

    return [
        TestCaseHistoryResponse(
            test_case_name=row.test_case_name,
            run_id=row.run_id,
            suite_name=row.suite_name,
            status=row.status,
            duration_ms=row.duration_ms,
            started_at=row.started_at,
            error_message=row.error_message
        )
        for row in result
    ]

@app.get("/analytics/dashboard", response_model=DashboardSummaryResponse)
async def get_dashboard_summary(db: Session = Depends(get_db)):
    total_runs=db.query(TestRun).count()

    passed_run = (
         db.query(TestRun).filter(func.lower(TestRun.status) == "passed").count()
         )
    failed_run = (db.query(TestRun).filter(func.lower(TestRun.status) == "failed").count())

    total_test_cases = db.query(TestCase).count()

    average_execution_time = (
        db.query(func.avg(TestCase.duration_ms))
        .scalar()
    )

    flaky_tests = (
        db.query(TestCase.name)
        .group_by(TestCase.name)
        .having(
            func.sum(
                case(
                    (func.lower(TestCase.status) == "passed", 1),
                    else_=0
                )
            ) > 0,
            func.sum(
                case(
                    (func.lower(TestCase.status) == "failed", 1),
                    else_=0
                )
            ) > 0
        )
        .count()
    )

    pass_rate = (
        (passed_run / total_runs) * 100
        if total_runs > 0
        else 0
    )

    return DashboardSummaryResponse(
        total_runs=total_runs,
        passed_runs=passed_run,
        failed_runs=failed_run,
        pass_rate=round(pass_rate, 2),
        total_test_cases=total_test_cases,
        average_execution_time_ms=round(
            average_execution_time or 0,
            2
        ),
        flaky_tests=flaky_tests
    )

@app.post("/test-runs/upload-junit")
async def upload_junit_results(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Check file type
    if not file.filename.lower().endswith(".xml"):
        return {
            "message": "Please upload a JUnit XML file"
        }

    # Save uploaded file temporarily
    temp_file = f"temp_{file.filename}"

    try:
        contents = await file.read()

        with open(temp_file, "wb") as output_file:
            output_file.write(contents)

        # Parse JUnit XML
        parsed_results = parse_junit_xml(temp_file)

        # Save results to database
        runs = save_junit_results(
            db,
            parsed_results
        )

        return {
            "message": "JUnit results imported successfully",
            "run_ids": [run.id for run in runs]
        }

    except Exception as error:
        db.rollback()

        return {
            "message": "Failed to import JUnit results",
            "error": str(error)
        }

    finally:
        import os

        if os.path.exists(temp_file):
            os.remove(temp_file)



@app.get(
    "/analytics/pass-rate-trend",
    response_model=list[DashboardPassRateTrendResponse]
)
async def get_dashboard_pass_rate_trend(
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            func.date(TestRun.started_at).label("run_date"),
            func.count(TestRun.id).label("total_runs"),
            func.sum(
                (TestRun.status == "passed").cast(Integer)
            ).label("passed_runs"),
            func.sum(
                (TestRun.status == "failed").cast(Integer)
            ).label("failed_runs"),
        )
        .group_by(func.date(TestRun.started_at))
        .order_by(func.date(TestRun.started_at))
        .all()
    )

    response = []

    for row in results:
        total_runs = row.total_runs or 0
        passed_runs = row.passed_runs or 0
        failed_runs = row.failed_runs or 0

        pass_rate = (
            (passed_runs / total_runs) * 100
            if total_runs > 0
            else 0
        )

        response.append(
            DashboardPassRateTrendResponse(
                run_date=row.run_date,
                total_runs=total_runs,
                passed_runs=passed_runs,
                failed_runs=failed_runs,
                pass_rate=round(pass_rate, 2)
            )
        )

    return response