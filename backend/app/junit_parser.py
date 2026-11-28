import xml.etree.ElementTree as ET


def parse_junit_xml(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()

    suites = []

    # Handle both <testsuites> and a single <testsuite>
    if root.tag == "testsuites":
        test_suites = root.findall("testsuite")
    elif root.tag == "testsuite":
        test_suites = [root]
    else:
        raise ValueError("Invalid JUnit XML format")

    for suite in test_suites:
        suite_name = suite.get("name", "Unknown Suite")

        test_cases = []

        for testcase in suite.findall("testcase"):
            test_name = testcase.get("name", "Unknown Test")

            # JUnit time is normally in seconds.
            time_value = testcase.get("time", "0")

            try:
                duration_ms = int(float(time_value) * 1000)
            except ValueError:
                duration_ms = 0

            status = "passed"
            error_message = None

            # Check for failure
            failure = testcase.find("failure")

            if failure is not None:
                status = "failed"
                error_message = (
                    failure.text
                    or failure.get("message")
                    or "Test failed"
                )

            # Check for error
            error = testcase.find("error")

            if error is not None:
                status = "failed"
                error_message = (
                    error.text
                    or error.get("message")
                    or "Test error"
                )

            # Check for skipped
            skipped = testcase.find("skipped")

            if skipped is not None:
                status = "skipped"

            test_cases.append(
                {
                    "name": test_name,
                    "status": status,
                    "duration_ms": duration_ms,
                    "error_message": error_message,
                }
            )

        suites.append(
            {
                "suite_name": suite_name,
                "test_cases": test_cases,
            }
        )

    return suites