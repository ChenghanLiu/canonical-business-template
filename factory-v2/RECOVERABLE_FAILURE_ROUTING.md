# Recoverable Customer Failures

The normal runner owns customer acceptance. A completed Builder still must have
a trustworthy Provider receipt and intact source/reference inputs before reaching
acceptance. The Provider, its retry policy and native initial image handoff are
unchanged.

UI Floor now runs inside the same build/readiness attempt as architecture checks,
before expensive compilation/runtime work. Known `UI floor regression` diagnostics
are preserved in `ui-floor.json` and sent as `uiFloor` evidence to the existing
Functional Fixer. Parser/tooling errors are not converted into customer failures.
The rule itself remains unchanged: this is not a CSS cascade or visual inference
system. Global styles alone may still produce conservative native-control findings.

Build repair remains evidence-driven: TypeScript diagnostics, Java compiler
errors, current Surefire assertion reports, and narrowly recognized Vite source
errors include file/line details where available, command, working directory and
receipt path. Unknown build failures, missing tooling, timeouts, abnormal exits,
and recognized resource/I/O failures stop rather than consume customer repair.
This is intentionally conservative, not universal build-error classification.

UI/build/startup/architecture failures select both existing test suites after
repair. API/browser failures retain targeted confirmation, remaining-suite checks
and the full final smoke/completeness pass. UI Floor, architecture, builds and
runtime readiness are rechecked after repair. No source is PASS merely because a
repair Provider completed. Missing test proof or changed test identities still
fail closed.

There is one shared Functional Fixer budget: zero to two rounds. Persistent
customer defects fail after the budget; no extra UI agent or repair loop exists.
Final required acceptance and optional presentation-stage gates are not weakened.

Provider-free verification:

```sh
python3.11 -B -m unittest discover -s tests -p 'test_recoverable_routing.py' -v
python3.11 -B -m unittest discover -s tests -p 'test_build_repair.py' -v
python3.11 -B tools/check_skeleton.py validation/my-routing-check
```

The full gate uses fake Provider subprocess fixtures, not real inference, and
does not start a customer Docker runtime. It includes the starter build checks.
