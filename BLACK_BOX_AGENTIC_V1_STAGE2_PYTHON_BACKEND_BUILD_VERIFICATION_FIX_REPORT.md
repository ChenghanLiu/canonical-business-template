# Black-Box Agentic V1 Stage 2 Python Backend Build Verification Fix Report

## Top Summary

1. Why did the Stage-2.2 Python/FastAPI customer return `BACKEND_BUILD = NOT_PRESENT`?

The independent backend verifier only recognized `backend/pom.xml` for Maven and `backend/package.json` for Node. The preserved Stage-2.2 generated backend had `backend/requirements.txt`, so the verifier treated it as absent instead of as a supported Python backend.

2. How is a Python backend now detected?

The verifier recognizes Python backends by normal technical metadata:

- `pyproject.toml`
- `requirements.txt`
- `requirements-dev.txt`
- `Pipfile`
- `poetry.lock`
- `uv.lock`

3. What independent verification is performed?

The Python verifier creates an isolated virtual environment, installs declared requirements when present, runs generic Python syntax validation with `compileall`, and runs declared pytest customer tests when present.

4. Are dependencies installed in isolation?

Yes. Python dependency installation runs inside a temporary venv created under the generated customer backend directory.

5. Are customer tests executed when present?

Yes, when Python tests exist and pytest is declared through project metadata/configuration.

6. Does FastAPI route/business parsing occur?

No. The verifier does not inspect routes, decorators, Pydantic models, roles, entities, workflows, response wrappers, or business endpoints.

7. Did Java/Node regressions remain green?

Yes. Maven and Node backend detection and command routing are covered by regression tests.

8. Did the preserved Stage-2.2 Python backend replay pass?

Yes. The preserved Python backend replay returned `PASS`.

9. Was Docker/runtime startup modified?

No. Docker availability remains a separate runtime-startup blocker.

10. Is this a generic framework capability rather than a customer-specific patch?

Yes. The change supports generic Python backend metadata and build mechanics only.

11. What is the next action?

`RERUN_BLACK_BOX_AGENTIC_V1_STAGE2_LIVE_CLOSURE_WITH_DOCKER_AVAILABLE`

## Implementation

Updated:

- `requirement-workflow/blackbox/generation/provider/boundary.py`

Added:

- `requirement-workflow/blackbox/generation/tests/test_backend_build_verifier.py`

The implementation separates backend existence from build strategy:

- no `backend/`: `NOT_PRESENT`
- Maven metadata: Maven verification
- Node metadata: Node verification
- Python metadata: Python verification
- backend exists but metadata unsupported: `UNSUPPORTED_BUILD_SYSTEM`

Python build evidence now records:

- `backendKind`
- `detectedBuildSystem`
- `metadataFiles`
- `pythonExecutable`
- `pythonVersion`
- `dependencyInstallStatus`
- `syntaxValidationStatus`
- `customerTestStatus`
- `customerTestCount`
- command evidence with bounded stdout/stderr tails
- `durationSeconds`

## Preserved Customer Replay

Replay target:

`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage22-live-verify-20260902195456/customer`

Replay result:

```json
{
  "status": "PASS",
  "backendKind": "PYTHON",
  "detectedBuildSystem": "PYTHON_METADATA",
  "metadataFiles": ["requirements.txt"],
  "pythonVersion": "Python 3.6.8",
  "dependencyInstallStatus": "PASS",
  "syntaxValidationStatus": "PASS",
  "customerTestStatus": "PASS",
  "customerTestCount": 1,
  "durationSeconds": 15.788
}
```

## Test Summary

- Python backend detector tests: PASS
- dependency/build verifier tests: PASS
- Python syntax tests: PASS
- customer test execution tests: PASS
- failure tests: PASS
- Java regression: PASS
- Node regression: PASS
- Stage 1 regression: PASS
- Stage 2/2.1 regression: PASS
- focused Python verifier tests: PASS, `11` tests
- full focused regression command: PASS, `62` tests
- syntax validation: PASS
- `git diff --check`: PASS
- `git fsck --full`: PASS
- backend `mvn test`: PASS, `26` tests
- backend `mvn package`: PASS
- frontend `npm run build`: PASS

## Production Rule Audit

Domain-Specific Production Rules Added = 0
Business Endpoint Parsing Added = NO
Runtime Response Wrapper Modeling Added = NO
Runtime Role Mapping Added = NO

The only response-wrapper/runtime-field text in production Stage-2 prompt files is prohibition or customer implementation freedom language, not a framework parser or runtime contract.

## Required Final Lines

Task = FIX_BLACK_BOX_AGENTIC_V1_STAGE2_PYTHON_BACKEND_BUILD_VERIFICATION
Task Type = BLACK_BOX_AGENTIC_STAGE_2_BOUNDED_GENERIC_BUILD_SUPPORT_FIX
Original Python Backend Detection = NOT_PRESENT
Python Backend Detection Implemented = YES
requirements.txt Supported = YES
pyproject.toml Supported = YES
Python Dependency Isolation Implemented = YES
Python Syntax Verification Implemented = YES
Python Customer Tests Executed When Present = YES
Python Backend May Pass Without Customer Tests = YES
Python Backend Classified As NOT_PRESENT Solely Because Maven/Node Missing = NO
FastAPI Business Route Parsing Added = NO
Pydantic DTO Introspection Added = NO
Generated Business Source Scanner Added = NO
Custom Runtime Interface DSL Added = NO
Domain-Specific Production Rules Added = 0

Maven Backend Regression = PASS
Node Backend Regression = PASS
Stage 1 Regression = PASS
Stage 2 Generation Boundary Regression = PASS
Stage 2.1 Result Boundary Regression = PASS
py_compile = PASS
git diff --check = PASS
git fsck --full = PASS

Stage 2.2 Python Customer Backend Replay Executed = YES
Stage 2.2 Python Customer Backend Replay = PASS

Generic Technical Build Capability Added = YES
Customer Business Semantics Added To Framework = NO
Customer Implementation Shape Contract Expanded = NO
Patch-Hell Risk From This Fix = LOW

Next Action = RERUN_BLACK_BOX_AGENTIC_V1_STAGE2_LIVE_CLOSURE_WITH_DOCKER_AVAILABLE

BLACK-BOX AGENTIC V1 STAGE 2 PYTHON BACKEND BUILD VERIFICATION FIX COMPLETE
