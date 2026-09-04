# bounded-customer-repair-prompt-v1

You are repairing a generated customer application.

Customer workspace:
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/customer`

Current repair round: 1
Maximum repair rounds: 2
Current customer source hash: `94c29fc78dd95ce1619949596f6ced00eeb5f295f153286a3101046e95191718`

Rules:
- Modify customer functional source/config only.
- Do not edit the framework repository.
- Do not edit raw requirements, frozen Acceptance Plan, coverage matrix, freeze manifest, backend/browser acceptance tests, Visual QA rules, UI diversity rules, or repair routing rules.
- Inspect the evidence and diagnose the root cause.
- Make the smallest coherent customer-only repair.
- Do not hard-code ACC IDs, fixture IDs, or expected acceptance responses.
- Do not bypass authorization, disable validation, delete failing features, hide required controls, or add wildcard bypasses solely to satisfy tests.
- Preserve unrelated working behavior.
- Run bounded customer-local checks before returning when practical.
- Write a structured repair result to the exact path below.

Repair result path:
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/customer/.blackbox-repair-control/round-1-repair-result.json`

Protected paths:
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/plan.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/matrix.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/freeze.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/api.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/browser.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/state.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/visual.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/visual-rules.json`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance`
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/acceptance/context.json`

Evidence bundle:
`/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/repair/round-1/repair-evidence-bundle.json`

Repairable findings:
```json
[
  {
    "findingId": "stage3:ACC-API",
    "stage": "STAGE_3_BACKEND_API",
    "failureOwner": "CUSTOMER_CODE",
    "expectedResult": "One increment changes zero to one and reads back one.",
    "actualResult": "Before={'count': 0}; post={'count': 2}; read-back={'count': 2}",
    "evidenceRefs": [],
    "evidence": {
      "obligationId": "ACC-API",
      "sourceRequirementIds": [
        "REQ-API"
      ],
      "status": "FAIL",
      "failureOwner": "CUSTOMER_CODE",
      "findings": [],
      "expectedResult": "One increment changes zero to one and reads back one.",
      "actualResult": "Before={'count': 0}; post={'count': 2}; read-back={'count': 2}",
      "httpInteractions": [
        {
          "id": "1",
          "method": "GET",
          "path": "/counter",
          "status": 200,
          "responseBody": {
            "count": 0
          }
        },
        {
          "id": "2",
          "method": "POST",
          "path": "/counter",
          "status": 200,
          "responseBody": {
            "count": 2
          }
        },
        {
          "id": "3",
          "method": "GET",
          "path": "/counter",
          "status": 200,
          "responseBody": {
            "count": 2
          }
        }
      ],
      "evidence": {
        "readBack": {
          "count": 2
        }
      },
      "durationSeconds": 0
    },
    "obligationId": "ACC-API",
    "sourceRequirementIds": [
      "REQ-API"
    ]
  },
  {
    "findingId": "stage4:ACC-UI",
    "stage": "STAGE_4_BROWSER_E2E",
    "failureOwner": "CUSTOMER_CODE",
    "expectedResult": "Increase changes zero to one and browser reload still shows one.",
    "actualResult": "Before=0; after action and reload=2",
    "evidenceRefs": [
      "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/ui.json",
      "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/desktop.png",
      "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/network.json",
      "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/console.json",
      "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/readback.json"
    ],
    "evidence": {
      "obligationId": "ACC-UI",
      "sourceRequirementIds": [
        "REQ-UI"
      ],
      "status": "FAIL",
      "failureOwner": "CUSTOMER_CODE",
      "findings": [],
      "expectedResult": "Increase changes zero to one and browser reload still shows one.",
      "actualResult": "Before=0; after action and reload=2",
      "browserEvidenceRefs": [
        "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/ui.json"
      ],
      "screenshotRefs": [
        "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/desktop.png"
      ],
      "networkEvidenceRefs": [
        "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/network.json"
      ],
      "consoleEvidenceRefs": [
        "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/console.json"
      ],
      "readBackEvidenceRefs": [
        "/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial/revalidation/stage4/readback.json"
      ],
      "durationSeconds": 0,
      "evidence": {
        "readBack": {
          "count": "2"
        }
      }
    },
    "obligationId": "ACC-UI",
    "sourceRequirementIds": [
      "REQ-UI"
    ]
  }
]
```

Prior repair history:
```json
[]
```

Required repair result JSON shape:
```json
{
  "schemaVersion": 1,
  "round": 1,
  "status": "FIXED | PARTIAL | NO_CHANGE | FAILED",
  "customerWorkspace": "/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage6-real-revalidation-smoke-20260904T224228Z/customer",
  "sourceFilesChanged": [],
  "summary": "",
  "findingsAddressed": [],
  "findingsNotAddressed": [],
  "customerLocalChecks": [],
  "unresolvedIssues": []
}
```
