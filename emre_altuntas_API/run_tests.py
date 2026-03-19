import html
import os
import sys
import time
import traceback
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone


DEFAULT_REPORT_DIR = os.getenv("REPORT_DIR", "reports")


class ReportingTestResult(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.test_records = []
        self._started_at = {}

    def startTest(self, test):
        self._started_at[test] = time.perf_counter()
        super().startTest(test)

    def addSuccess(self, test):
        self._record(test, "passed")
        super().addSuccess(test)

    def addFailure(self, test, err):
        self._record(test, "failed", self._format_err(err))
        super().addFailure(test, err)

    def addError(self, test, err):
        self._record(test, "error", self._format_err(err))
        super().addError(test, err)

    def addSkip(self, test, reason):
        self._record(test, "skipped", reason)
        super().addSkip(test, reason)

    def addExpectedFailure(self, test, err):
        self._record(test, "expected_failure", self._format_err(err))
        super().addExpectedFailure(test, err)

    def addUnexpectedSuccess(self, test):
        self._record(test, "unexpected_success")
        super().addUnexpectedSuccess(test)

    def _record(self, test, status, details=None):
        started_at = self._started_at.pop(test, None)
        duration = 0.0 if started_at is None else time.perf_counter() - started_at
        self.test_records.append(
            {
                "id": test.id(),
                "name": test._testMethodName,
                "class_name": test.__class__.__name__,
                "module": test.__class__.__module__,
                "status": status,
                "duration_seconds": round(duration, 3),
                "details": details,
            }
        )

    @staticmethod
    def _format_err(err):
        return "".join(traceback.format_exception(*err)).strip()


class ReportingTestRunner(unittest.TextTestRunner):
    resultclass = ReportingTestResult


def ensure_report_dir(path):
    os.makedirs(path, exist_ok=True)


def build_summary(result, started_at_utc):
    elapsed = round(result.testsRun and sum(r["duration_seconds"] for r in result.test_records) or 0, 3)
    return {
        "generated_at_utc": started_at_utc.isoformat(),
        "tests_run": result.testsRun,
        "passed": len([r for r in result.test_records if r["status"] == "passed"]),
        "failed": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "expected_failures": len(result.expectedFailures),
        "unexpected_successes": len(result.unexpectedSuccesses),
        "duration_seconds": elapsed,
    }


def write_json_report(report_dir, summary, test_records):
    import json

    path = os.path.join(report_dir, "report.json")
    with open(path, "w", encoding="utf-8") as report_file:
        json.dump({"summary": summary, "tests": test_records}, report_file, indent=2)
    return path


def write_junit_xml(report_dir, summary, test_records):
    testsuite = ET.Element(
        "testsuite",
        name="pet_api_tests",
        tests=str(summary["tests_run"]),
        failures=str(summary["failed"]),
        errors=str(summary["errors"]),
        skipped=str(summary["skipped"]),
        time=f'{summary["duration_seconds"]:.3f}',
        timestamp=summary["generated_at_utc"],
    )

    for record in test_records:
        testcase = ET.SubElement(
            testsuite,
            "testcase",
            classname=f'{record["module"]}.{record["class_name"]}',
            name=record["name"],
            time=f'{record["duration_seconds"]:.3f}',
        )
        if record["status"] == "failed":
            failure = ET.SubElement(testcase, "failure", message="test failure")
            failure.text = record["details"] or ""
        elif record["status"] == "error":
            error = ET.SubElement(testcase, "error", message="test error")
            error.text = record["details"] or ""
        elif record["status"] == "skipped":
            skipped = ET.SubElement(testcase, "skipped", message=record["details"] or "skipped")
            skipped.text = record["details"] or ""

    path = os.path.join(report_dir, "report.xml")
    ET.ElementTree(testsuite).write(path, encoding="utf-8", xml_declaration=True)
    return path


def write_html_report(report_dir, summary, test_records):
    rows = []
    for record in test_records:
        details = html.escape(record["details"] or "")
        rows.append(
            "<tr>"
            f"<td>{html.escape(record['name'])}</td>"
            f"<td>{html.escape(record['status'])}</td>"
            f"<td>{record['duration_seconds']:.3f}s</td>"
            f"<td><pre>{details}</pre></td>"
            "</tr>"
        )

    path = os.path.join(report_dir, "report.html")
    body = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Pet API Test Report</title>
  <style>
    :root {{ color-scheme: light; }}
    body {{ font-family: Helvetica, Arial, sans-serif; margin: 32px; background: #f6f8fb; color: #16202a; }}
    h1 {{ margin-bottom: 8px; }}
    .summary {{ display: grid; grid-template-columns: repeat(4, minmax(120px, 1fr)); gap: 12px; margin: 20px 0 28px; }}
    .card {{ background: #fff; border: 1px solid #d9e0e8; border-radius: 10px; padding: 14px; }}
    .label {{ font-size: 12px; text-transform: uppercase; color: #607080; }}
    .value {{ font-size: 24px; font-weight: 700; margin-top: 6px; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #d9e0e8; }}
    th, td {{ padding: 12px; border-bottom: 1px solid #e5eaf0; text-align: left; vertical-align: top; }}
    th {{ background: #eef3f8; }}
    pre {{ margin: 0; white-space: pre-wrap; word-break: break-word; }}
  </style>
</head>
<body>
  <h1>Pet API Test Report</h1>
  <p>Generated at: {html.escape(summary["generated_at_utc"])}</p>
  <div class="summary">
    <div class="card"><div class="label">Tests</div><div class="value">{summary["tests_run"]}</div></div>
    <div class="card"><div class="label">Passed</div><div class="value">{summary["passed"]}</div></div>
    <div class="card"><div class="label">Failed</div><div class="value">{summary["failed"] + summary["errors"]}</div></div>
    <div class="card"><div class="label">Duration</div><div class="value">{summary["duration_seconds"]:.3f}s</div></div>
  </div>
  <table>
    <thead>
      <tr>
        <th>Test</th>
        <th>Status</th>
        <th>Duration</th>
        <th>Details</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as report_file:
        report_file.write(body)
    return path


def main():
    started_at_utc = datetime.now(timezone.utc)
    ensure_report_dir(DEFAULT_REPORT_DIR)

    suite = unittest.defaultTestLoader.discover("tests")
    runner = ReportingTestRunner(verbosity=2)
    result = runner.run(suite)

    summary = build_summary(result, started_at_utc)
    json_path = write_json_report(DEFAULT_REPORT_DIR, summary, result.test_records)
    xml_path = write_junit_xml(DEFAULT_REPORT_DIR, summary, result.test_records)
    html_path = write_html_report(DEFAULT_REPORT_DIR, summary, result.test_records)

    print(f"\nJSON report: {json_path}")
    print(f"JUnit XML report: {xml_path}")
    print(f"HTML report: {html_path}")

    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
