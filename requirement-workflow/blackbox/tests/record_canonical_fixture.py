"""Record deterministic structural evidence, without live providers or runtimes."""

import json
from pathlib import Path
import sys

from test_canonical_runner import CanonicalRunnerTests


def main():
    destination = Path(sys.argv[1]).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    fixture = CanonicalRunnerTests()
    fixture.setUp()
    try:
        result = fixture.runner.run()
        trace = json.loads(fixture.runner.store.trace_path.read_text())
        payload = {"executionType": "DETERMINISTIC_STRUCTURAL_FIXTURE", "liveCodexInvocations": 0,
            "liveCustomerBenchmark": False, "expensiveBoundariesMocked": True,
            "nativeIntakeCompilerHooksAndPrompts": True, "result": result,
            "producerTrace": trace, "boundaryCalls": fixture.services.calls,
            "temporaryFixturePathsRetained": False}
        (destination / "structural-fixture-result.json").write_text(json.dumps(payload, indent=2) + "\n")
        (destination / "production-artifact-graph.json").write_text(json.dumps(fixture.runner.graph.describe(), indent=2) + "\n")
        print(json.dumps({"status": result["status"], "evidence": str(destination), "liveRuns": 0}))
    finally:
        fixture.doCleanups()


if __name__ == "__main__":
    main()
