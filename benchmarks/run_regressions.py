"""Write test names and outcomes without stack traces or host paths."""
from pathlib import Path
import json
from time import time_ns
import unittest

from test_oxpu_corrections import SEEDS


class Results(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def main():
    root = Path(__file__).resolve().parent
    suite = unittest.defaultTestLoader.discover(str(root))
    result = Results()
    suite.run(result)
    failed = [test.id() for test, _ in result.errors + result.failures]
    ok = result.wasSuccessful() and result.testsRun == len(result.passed) and result.testsRun >= 46
    summary = dict(status="PASS" if ok else "FAIL", ran=result.testsRun,
                   passed=result.passed, failed=failed, skipped=len(result.skipped),
                   randomized_seeds=dict(zip(("16","144"),SEEDS)), physical_execution=False)
    out = root.parent/"results"/f"regressions_{time_ns()}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(summary,indent=2)+"\n", encoding="utf-8")
    print(f"{len(result.passed)}/{result.testsRun} passed")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

