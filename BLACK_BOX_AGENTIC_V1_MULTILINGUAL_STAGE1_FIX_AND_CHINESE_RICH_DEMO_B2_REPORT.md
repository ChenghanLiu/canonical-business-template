# Multilingual Stage-1 Fix And Chinese Rich Demo B2

Phase A = PASS
B2 = BLOCKED
First Blocking Owner = SOURCE_REQUIREMENTS
First Blocker = REQ_027_UNDEFINED_KEY_CONTROLS
Recommended Next Action = CLARIFY_B2_REQUIREMENTS_REQ_027_AND_REQ_028

## 1. Chinese Stage-1 Root Cause

The historical B lineage had 47 Chinese sources and zero obligations. Production
compiler.py used action, actor, negation, persistence and ambiguity word tables;
observability.py required an English modal CLAUSE and English predicate regexes.
quality.py reparsed both action and expectedResult through that same lexical gate.
Thus partial Chinese keyword support could not overcome the English-only
observation predicate. The downstream evidence.py selectors already used stable
frozen enums and were not the cause.

A8 and the historical blocked B were neither rerun nor modified. Verified
1154 historical file hashes remain unchanged.

## 2. Generic Multilingual Fix

One MODEL_SEMANTIC_V1 compiler invokes the configured general Codex CLI model in a
fresh confined output workspace. Original text, source IDs, line provenance and
hashes remain authoritative. No translation artifact, Chinese keyword table,
second language router, domain production rules, or generation Master Prompt
change was added.

Typed observations contain one scalar kind, trigger and outcome, plus persistence,
authorization and negative-case strengths. Deterministic checks validate exact
schema/fields/types, IDs, source quote provenance and complete quote-span coverage,
hash identity and strength/modality consistency. VISUAL maps to BROWSER + VISUAL.
Quality checks use typed metadata, not English/Chinese prose. Stages 3/4/5 continue
selecting only frozen evidenceRequirements.

Production/documentation/test changes are listed in
[multilingual-stage1-acceptance-compilation-fix-result.json](multilingual-stage1-acceptance-compilation-fix-result.json).
New plans require the semantic metadata; existing frozen v1 downstream artifacts
remain readable. Sources conservatively default to REQUIRED, with explicit
[OPTIONAL]/[DOCUMENTARY] markers for other classifications.

## 3. Regression Proof

Final Stage 1-7 result: 391 PASS, 1 existing opt-in skip,
zero failures/errors. Stage totals (passed): stage1=64, stage2=171, stage3=19, stage4=24, stage5=22, stage6=47, stage7=44.

Framework Maven test and package PASS (26 JUnit tests); frontend build
PASS; Python syntax (63 files), git diff --check and git fsck --full PASS.

Real gpt-6-astra paired compilation proves English/Chinese backend, browser,
visual, compound, product-language and negative semantics, plus fail-closed
ambiguity and unknown semantics. The corrected live fixture has 16 sources,
18 obligations, and four intentionally ambiguous/unknown sources. Both languages
produce matching routing/atomic decomposition for all eight pairs.

The first live verification fixture failed, and its evidence is preserved:
ownership compiled equivalently into three atoms rather than the assumed one;
the visual pair was not fully equivalent; and the zero-quantity operation was
unspecified. The test inputs/check were corrected in Phase A, without a routing
fallback or weakened ambiguity gate. The successful real response is now a
permanent replay fixture. Offline legacy tests use explicitly labeled expected
responses, not fabricated live transcripts.

Evidence:
- /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/multilingual-stage1-fix-20260905T185500Z/final-regression/full-regression-result.json
- /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/multilingual-stage1-fix-20260905T185500Z/final-regression/framework-build-health.json
- /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/multilingual-stage1-fix-20260905T185500Z/live-parity-result.json
- /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/multilingual-stage1-fix-20260905T185500Z/live-parity-v2-result.json

## 4. Fresh Benchmark B2

Lineage: java-spring-boot-stable-track-benchmark-b2-rich-demo-chinese-20260905T190500Z
Exactly one clean attempt. Docker version/ps/Compose, managed ChatGPT auth, Codex,
Java/Maven, Node and actual Playwright preflight all passed.

Stage 1 processed 30 original Chinese sources into 242 candidate required
obligations: 96 BACKEND_API, 146 BROWSER, and 62 VISUAL (already included in BROWSER).
Source accounting is 30/30 with zero orphan sources, but only 28/30 sources have
no blocking ambiguity. Unknown routing values = 0.

Native status: NEEDS_REQUIREMENT_CLARIFICATION.
The emitted freeze manifest carries that non-PASS status; it is not a valid PASS
freeze. No UI brief, Master Prompt, whole-app generation, customer source, adapters
or acceptance execution was started.

First blocker, REQ-027: “关键控件” does not specify which visible controls must be
included. Second blocker, REQ-028: “十二条两名会员各自拥有的预约” leaves total-versus-
per-member quantity ambiguous. These were recorded, not edited or rerun.

The model also expanded role/state/screen/viewport combinations into 242
candidates, exceeding the intended approximately 35-50. REQ-027 alone produced 54
layout observations. This is a separate semantic-granularity limitation, not
evidence of a successful rich-demo acceptance plan. No candidates were merged,
dropped or reclassified during the active benchmark.

## 5. Demo Richness

Specified: three roles (administrator, staff, member); venues, equipment,
reservations and overview; at least four demo users, three venues, three equipment
types and twelve bookings with at least four seeded states. Total-versus-per-member
booking count still requires clarification.

Observed generated roles/modules/users/records/states: none. Customer generation
was not reached; planned richness is not claimed as implemented richness.

## 6. Web Asset Proof

Real WEB imagery and zero AI imagery were planned through the existing acquisition
boundary. Candidate provenance was checked on the publisher pages:
[court photo, CC0](https://commons.wikimedia.org/wiki/File:Badminton_court_view.jpg)
and [racket photo, CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Badminton_racket.jpg).

Acquired assets = 0; AI images used = 0; remote-only required assets = 0.
Customer provenance/local-render/archive/restore proof = NOT_REACHED.
Candidate metadata and generic framework asset regressions do not establish
successful B2 asset acquisition.

## 7. Acceptance

Initial whole-app generations = 0.
First-pass acceptance = NOT_REACHED (0 executed, 242 unfrozen candidate obligations).
Stages 2/3/4/5 = NOT_REACHED. Repair rounds = 0.
Final customer acceptance = NOT_REACHED, not 100 percent.
No manual customer edits or manual acceptance/oracle edits occurred.

## 8. Delivery / Restore

Portable delivery = NOT_REACHED. Fresh restore = NOT_REACHED.
No customer workspace or B2 runtime was created.
Owned containers started/stopped = 0/0; preexisting container IDs are unchanged.
Framework functional/domain-specific changes during B2 = 0.
Requirements, prompt, original-language semantic result and blocked plan hashes
are preserved in blocked-artifact-hashes.json. Framework snapshot matched before
writing the requested reporting artifacts.

B2 wall-clock from preflight to stop: 113.268 seconds.
Stage-1 execution: 107.77 seconds.
Phase-A recorded evidence window: 720.674 seconds.
Combined recorded evidence window through B2 stop:
880.937 seconds.
The earlier read-only diagnosis was not separately timed.

## 9. Limits

The multilingual fix is demonstrated for English and Simplified Chinese, not every
language. Model-assisted semantics can over-decompose or misinterpret requirements;
structural validation cannot mathematically prove arbitrary prose is semantically
atomic, correct or unambiguous. B2's 242-candidate expansion makes this limitation
concrete. No framework fix or patch-and-rerun was attempted after B2 began.

There is no generated Chinese application, customer build/runtime proof, browser
business acceptance, Visual QA, asset portability, delivery or restore result for
B2. The first blocker belongs to the newly authored source wording, not the former
English-only parser. Clarify REQ-027 and REQ-028 under a separate authorized task;
retain this blocked lineage unchanged. Reconsider candidate granularity before
any subsequent benchmark, without weakening acceptance coverage.

Recommended next action:
CLARIFY_B2_REQUIREMENTS_REQ_027_AND_REQ_028

MULTILINGUAL STAGE1 FIX + JAVA/SPRING BOOT RICH CHINESE BENCHMARK B2 BLOCKED
