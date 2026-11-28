from datetime import datetime, timedelta
import random
import string

from app.database import SessionLocal
from app.model import TestSuite, TestRun, TestCase


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

NUMBER_OF_RUNS_PER_SUITE = 10

random.seed(42)


# ---------------------------------------------------------
# Test suite definitions
# ---------------------------------------------------------

SUITES = [
    {
        "name": "PUSCH_UL_Regression",
        "description": "PUSCH uplink PHY regression tests",
        "tests": [
            "PUSCH_DMRS_Config",
            "PUSCH_Timing_Window",
            "PUSCH_MultiSlot",
            "PUSCH_HighSpeed",
            "PUSCH_UL_Throughput",
            "PUSCH_UL_MCS_Validation",
            "PUSCH_RB_Allocation",
            "PUSCH_Layer_Validation",
        ],
    },
    {
        "name": "PUCCH_UL_Regression",
        "description": "PUCCH uplink PHY regression tests",
        "tests": [
            "PUCCH_Format_0",
            "PUCCH_Format_1",
            "PUCCH_Format_2",
            "PUCCH_Timing_Validation",
            "PUCCH_SR_Validation",
            "PUCCH_HARQ_Validation",
            "PUCCH_DMRS_Validation",
        ],
    },
    {
        "name": "PRACH_Validation",
        "description": "PRACH detection and configuration validation",
        "tests": [
            "PRACH_Detection",
            "PRACH_Preamble",
            "PRACH_Timing",
            "PRACH_Frequency_Offset",
            "PRACH_Root_Sequence",
            "PRACH_Configuration",
        ],
    },
    {
        "name": "ORAN_Fronthaul",
        "description": "O-RAN fronthaul and U-Plane validation",
        "tests": [
            "UPlane_Header_Validation",
            "UPlane_Slot_ID",
            "UPlane_Symbol_Number",
            "UPlane_Payload_Validation",
            "ORAN_Timing_Window",
            "ORAN_MultiSection",
            "ORAN_Control_Flags",
            "ORAN_DMRS_Symbol_Index",
        ],
    },
    {
        "name": "PHY_Integration",
        "description": "Layer-1 PHY integration validation",
        "tests": [
            "PHY_DL_Integration",
            "PHY_UL_Integration",
            "PHY_Timing_Validation",
            "PHY_Buffer_Validation",
            "PHY_Configuration",
            "PHY_Throughput",
            "PHY_MultiSlot",
        ],
    },
    {
        "name": "DL_PHY_Regression",
        "description": "Downlink PHY regression tests",
        "tests": [
            "PDSCH_Validation",
            "PDCCH_Validation",
            "DL_DMRS_Config",
            "DL_MultiSlot",
            "DL_Throughput",
            "DL_MCS_Validation",
            "DL_RB_Allocation",
        ],
    },
    {
        "name": "ULMCT_Validation",
        "description": "ULMCT and signal-delay validation",
        "tests": [
            "ULMCT_Signal_Delay",
            "ULMCT_Timing",
            "ULMCT_BFN_Validation",
            "ULMCT_Microsecond_Conversion",
            "ULMCT_UL_PHY",
            "ULMCT_DMRS",
        ],
    },
    {
        "name": "CatB_Capacity",
        "description": "O-RAN CatB capacity and multi-slot tests",
        "tests": [
            "CatB_Capacity_Basic",
            "CatB_MultiSlot",
            "CatB_MultiSection",
            "CatB_Control_Flags",
            "CatB_DMRS_Index",
            "CatB_Invalid_Update",
            "CatB_20MHz_UL",
            "CatB_PRB_Validation",
        ],
    },
    {
        "name": "PHY_Testbench",
        "description": "Lower-layer PHY testbench validation",
        "tests": [
            "Testbench_PUSCH",
            "Testbench_PUCCH",
            "Testbench_PDSCH",
            "Testbench_PRACH",
            "Testbench_DMRS",
            "Testbench_Numerology",
            "Testbench_MultiLayer",
        ],
    },
    {
        "name": "L1_System_Regression",
        "description": "Complete Layer-1 system regression",
        "tests": [
            "L1_System_Startup",
            "L1_UL_Regression",
            "L1_DL_Regression",
            "L1_Timing",
            "L1_Memory",
            "L1_Integration",
            "L1_Performance",
            "L1_End_To_End",
        ],
    },
]


# ---------------------------------------------------------
# Helper functions
# ---------------------------------------------------------

def generate_commit_sha():
    characters = string.hexdigits.lower()
    return "".join(random.choice(characters[:16]) for _ in range(8))


def generate_duration(test_name):
    """
    Generate realistic execution times.
    Some tests intentionally take longer.
    """

    if "Throughput" in test_name:
        return random.randint(1000, 3000)

    if "Integration" in test_name:
        return random.randint(800, 2200)

    if "MultiSlot" in test_name:
        return random.randint(700, 1800)

    if "Performance" in test_name:
        return random.randint(1200, 2500)

    return random.randint(100, 1000)


def generate_status(test_name):
    """
    Most tests pass.
    A few selected tests intentionally become flaky.
    """

    flaky_tests = {
        "PUSCH_Timing_Window",
        "UPlane_Timing_Window",
        "PRACH_Timing",
        "CatB_Invalid_Update",
        "L1_Timing",
    }

    if test_name in flaky_tests:
        value = random.random()

        if value < 0.30:
            return "failed"

        return "passed"

    value = random.random()

    if value < 0.88:
        return "passed"

    if value < 0.97:
        return "failed"

    return "skipped"


def generate_error(test_name):
    errors = [
        f"Timing mismatch detected in {test_name}",
        f"Payload validation failed for {test_name}",
        f"Unexpected symbol index in {test_name}",
        f"Configuration mismatch in {test_name}",
        f"PHY validation failed for {test_name}",
        f"Timeout while executing {test_name}",
    ]

    return random.choice(errors)


def generate_trigger():
    return random.choice(
        [
            "github_actions",
            "jenkins",
            "manual",
        ]
    )


# ---------------------------------------------------------
# Main seed function
# ---------------------------------------------------------

def seed_database():

    db = SessionLocal()

    try:

        print("Starting database seeding...")

        # -------------------------------------------------
        # Remove existing test data
        # -------------------------------------------------

        print("Removing existing test data...")

        db.query(TestCase).delete()
        db.query(TestRun).delete()
        db.query(TestSuite).delete()

        db.commit()

        # -------------------------------------------------
        # Create suites
        # -------------------------------------------------

        created_suites = []

        for suite_data in SUITES:

            suite = TestSuite(
                name=suite_data["name"],
                description=suite_data["description"],
                created_at=datetime.utcnow(),
            )

            db.add(suite)
            db.flush()

            created_suites.append(
                (
                    suite,
                    suite_data["tests"],
                )
            )

        db.commit()

        print(f"Created {len(created_suites)} test suites.")

        # -------------------------------------------------
        # Create test runs
        # -------------------------------------------------

        total_runs = 0
        total_cases = 0

        base_date = datetime.utcnow() - timedelta(days=60)

        for suite, test_names in created_suites:

            for run_number in range(NUMBER_OF_RUNS_PER_SUITE):

                # Spread runs across the last 60 days
                started_at = base_date + timedelta(
                    days=(run_number * 6) + random.randint(0, 2),
                    hours=random.randint(8, 18),
                    minutes=random.randint(0, 59),
                )

                triggered_by = generate_trigger()

                test_cases = []

                for test_name in test_names:

                    status = generate_status(test_name)

                    duration_ms = generate_duration(test_name)

                    error_message = None

                    if status == "failed":
                        error_message = generate_error(test_name)

                    test_case = TestCase(
                        name=test_name,
                        status=status,
                        duration_ms=duration_ms,
                        error_message=error_message,
                        created_at=started_at,
                    )

                    test_cases.append(test_case)

                # Determine overall run status
                statuses = [case.status for case in test_cases]

                if "failed" in statuses:
                    run_status = "failed"
                elif all(status == "skipped" for status in statuses):
                    run_status = "partial"
                else:
                    run_status = "passed"

                # Calculate run duration
                total_duration = sum(
                    case.duration_ms for case in test_cases
                )

                finished_at = started_at + timedelta(
                    milliseconds=total_duration
                )

                test_run = TestRun(
                    test_suite_id=suite.id,
                    triggered_by=triggered_by,
                    started_at=started_at,
                    finished_at=finished_at,
                    status=run_status,
                    git_commit_sha=generate_commit_sha(),
                )

                db.add(test_run)
                db.flush()

                # Connect test cases to this run
                for test_case in test_cases:
                    test_case.test_run_id = test_run.id
                    db.add(test_case)

                total_runs += 1
                total_cases += len(test_cases)

        db.commit()

        print("----------------------------------------")
        print("Database seeding completed successfully!")
        print("----------------------------------------")
        print(f"Test Suites : {len(created_suites)}")
        print(f"Test Runs   : {total_runs}")
        print(f"Test Cases  : {total_cases}")
        print("----------------------------------------")

    except Exception as error:

        db.rollback()

        print("ERROR while seeding database:")
        print(error)

        raise

    finally:

        db.close()


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------

if __name__ == "__main__":
    seed_database()