from datetime import datetime
from pydantic import BaseModel
from datetime import date

class TestCaseCreate(BaseModel):
    name: str
    status: str
    duration_ms: int
    error_message: str | None = None

class TestRunCreate(BaseModel):
    suite_name: str
    triggered_by: str
    started_at: datetime
    finished_at: datetime
    status: str
    git_commit_sha: str | None = None
    test_cases: list[TestCaseCreate]

class TestRunResponse(BaseModel):
    id: int
    suite_name: str
    triggered_by: str
    started_at: datetime
    finished_at: datetime
    status: str
    git_commit_sha: str | None = None

class TestCaseResponse(BaseModel):
    id: int
    name: str
    status: str
    duration_ms: int
    error_message: str | None = None

class TestRunDetailResponse(BaseModel):
    id: int
    suite_name: str
    triggered_by: str
    started_at: datetime
    finished_at: datetime
    status: str
    git_commit_sha: str | None = None
    test_cases: list[TestCaseResponse]

class TestSuiteResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    created_at: datetime

class TestSuiteTrendResponse(BaseModel):
    suite_name: str
    total_runs: int
    passed_runs: int
    failed_runs: int
    pass_rate: float

class TestRunTrendResponse(BaseModel):
    run_date: datetime
    total_runs: int
    passed_runs: int
    failed_runs: int
    pass_rate: float

class FlakyTestResponse(BaseModel):
    name: str
    total_runs: int
    passed_runs: int
    failed_runs: int

class ExecutionTimeResponse(BaseModel):
    suite_name: str
    average_duration_ms: float

class TestCaseHistoryResponse(BaseModel):
    test_case_name: str
    run_id: int
    suite_name: str
    status: str
    duration_ms: float
    started_at: datetime
    error_message: str | None = None

class DashboardSummaryResponse(BaseModel):
    total_runs: int
    passed_runs: int
    failed_runs: int
    pass_rate: float
    total_test_cases: int
    average_execution_time_ms: float
    flaky_tests: int

class TestSuiteDetail(BaseModel):
    id: int
    triggered_by: str
    status: str
    started_at: datetime

class DashboardPassRateTrendResponse(BaseModel):
    run_date: date
    total_runs: int
    passed_runs: int
    failed_runs: int
    pass_rate: float