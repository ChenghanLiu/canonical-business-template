# Safe Disk Cleanup and Docker Recovery

Mode: CONSERVATIVE_LOCAL_STORAGE_RECOVERY. Result: INCOMPLETE.

The filesystem recovered **12.65 GiB (13.58 GB)** of observed free space, ending at
**12.96 GiB (13.91 GB)**. Source and Git integrity checks pass. Docker did not
recover, and the 20 GB free-space target was not reached. No customer benchmark,
whole-app generation, framework development or restore proof was run.

## Measurement Basis

Initial recorded free space: 331,608,064 bytes. Final recorded free space:
13,910,405,120 bytes. Net observed gain: 13,578,797,056 bytes.
The initial interactive df reported 321 MiB; the subsequent persisted baseline
recorded 316.25 MiB. Free space fluctuated during work. These are measured snapshots,
not a claim that cache sizes translate one-for-one into physical reclamation.

**Category sizes below are allocated file/cache bytes removed**, measured by du
or file allocated blocks. They are not independent physical-reclamation readings.
APFS allocation/shared blocks, delayed reclamation and other system activity can
make their sum differ from the net filesystem gain. Per-operation free-space
readings are retained in the removal receipts.

Before-cleanup report: [BEFORE_CLEANUP_REPORT.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/BEFORE_CLEANUP_REPORT.md).
Full home/cache/temp/package/run/customer audit, including inaccessible macOS
directories: [before-audit.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/before-audit.json).

## Cleanup Breakdown

| Category | Before Size | Removed Size | After Size | Actions | Risk Classification |
| --- | --- | --- | --- | --- | --- |
| Confirmed temporary test uploads | 98.77 MiB | 98.77 MiB | 0 | Removed test-owned upload copies | Low; test configuration proves ownership |
| Go build cache | 126.55 MiB | 126.55 MiB | 0 | Removed compiler cache | Low; regenerable, no active Go build |
| Gradle JAR transform cache | 1.15 GiB | 1.15 GiB | 0 | Removed inactive jars-9 cache | Low; regenerable; no open cache lock |
| Global npm download cache | 1.96 GiB | 1.96 GiB | 0 | Removed only _cacache | Low; package download cache |
| Homebrew download archives | 0.65 GiB | 0.65 GiB | 0 | Removed cached archives, not installed software | Low; re-downloadable cache |
| Historical copied Maven caches | 4.93 GiB | 4.93 GiB | 8 KiB | Removed 47,832 byte-identical duplicate files | Low; retained global copy verified for every file |
| Historical npm cache copies | 5.78 GiB | 5.78 GiB | 0 | Removed three exact _cacache subdirectories | Low; regenerate from package manifests |
| Global Maven repository | 1.64 GiB | 0 | 1.64 GiB | Preserved | Reusable dependencies retained |
| Playwright/browser cache | 1.08 GiB | 0 | 1.08 GiB | Preserved both referenced revisions | Required runtime dependencies |
| Active Codex runtime | 1.56 GiB | 0 | 1.56 GiB | Preserved entirely | Active authoritative runtime |
| Docker build cache/images/containers/networks/volumes | Daemon usage unavailable | 0 | Usage unavailable | No Docker resource deletion or prune | Unknown ownership preserved |
| Docker VM disk | About 50 GiB allocated during audit | 0 manually removed | Preserved | No direct disk-image operation | Persistent storage protected |
| Canonical reports, source fixtures and run evidence | About 3.37 GiB | 0 | Preserved | No evidence tree cleanup | Protected historical evidence |

The Maven row's residual 8 KiB comprises nonmatching files retained in the two A3
cache copies. The global Maven repository was never cleaned. Recovered build-output
totals combine Go and Gradle; historical npm copies are counted only in benchmark
transient artifacts, not again in global npm.

## Exact Removals

Entire selected cache/output directories removed:

- /private/var/folders/y1/dqmzk9s123vg5n8mxmfprjdm0000gn/T/ops-template-test-uploads
- /Users/liuchenghan/Library/Caches/go-build
- /Users/liuchenghan/.gradle/caches/jars-9
- /Users/liuchenghan/.npm/_cacache
- /Users/liuchenghan/Library/Caches/Homebrew/downloads
- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/customer/.runtime/npm-cache/_cacache
- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/customer/.local/npm/_cacache
- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/.blackbox-validation-mu8o87kh/customer/.local/npm/_cacache

Individual duplicate Maven files, not the enclosing runtime trees, were removed
under these exact roots:

- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/customer/.runtime/m2
- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/customer/.local/m2
- /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/.blackbox-validation-mu8o87kh/customer/.local/m2

The [exact duplicate-file manifest](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/duplicate-cache-plan.json) lists all
47,832 deleted Maven paths, retained global-copy paths, SHA-256 hashes and allocated
sizes. Each match was revalidated before deletion. Customer non-cache manifests
match before/after. Source, logs, test evidence, .local/runtime-data and customer/data
were retained. No meaningful generated customer source or restore source was removed.

Initial exact cache plan: [cache-cleanup-plan.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/cache-cleanup-plan.json).
Later Gradle classification: [gradle-cache-plan.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/gradle-cache-plan.json).
Execution receipts: cache-removal-0.json through cache-removal-3.json,
gradle-cache-removal.json and duplicate-cache-removal.json in the same evidence folder.

## Preserved Items

All active source, .git objects/history, Desktop projects, Documents, Downloads,
SSH material, credentials and environment configuration were untouched. No
git reset/clean, Git GC/repack/prune, global filesystem cleanup or Docker prune ran.

Both Chromium revisions were retained: the framework references revision 1243;
the retained npx Playwright installation references revision 1234. The active
Codex Python runtime remains executable and reports Python 3.12.14.

The Codex Sparkle update cache was preserved because an updater was active.
JetBrains caches were not blanket-deleted; they can include local history and
recovery material. Unknown user/application temp files and OS update snapshots
were preserved. The existing framework target, dist and node_modules were retained.

The runs tree was classified conservatively: historical evidence and source fixtures
were protected; runtime/build copies, dependency directories and logs were audited,
but no run evidence or canonical package was deleted merely because it was large.

## Docker Recovery Attempts

1. Before cleanup, docker info timed out at 15 seconds. Daemon storage/resource
   inventory was therefore unavailable.
2. After package cleanup and again after the duplicate-cache phase, bounded
   docker info checks timed out at 20 seconds. Direct socket /_ping returned zero
   bytes before its five-second timeout; Desktop status also timed out.
3. Supported docker desktop restart --timeout 120 failed after 120.15 seconds:
   Docker Desktop could not stop its own processes; context deadline exceeded.
4. A normal macOS quit request returned successfully. The VM process subsequently
   exited, while old Desktop/backend processes remained. A normal launch followed
   by three spaced readiness checks still produced ten-second info timeouts.
5. With VM absence confirmed, only five verified user-owned Docker service/Desktop
   PIDs received SIGTERM: 13546, 13548, 13549, 13583 and 13584. No SIGKILL was used.
   After a bounded 30-second wait, only backend PID 13546 remained.
6. Final docker info fails promptly with "Cannot connect to the Docker daemon"
   at unix:///Users/liuchenghan/.docker/run/docker.sock. Direct socket curl exits 7.
   Compose itself responds: v2.39.2-desktop.1.

Final remaining process: PID 13546, UID 501, state S,
 /Applications/Docker.app/Contents/MacOS/com.docker.backend.

The engine is unavailable. The internal cause of its shutdown/startup failure is
not established. Low disk pressure has been relieved, but that alone did not
recover Docker. No Docker disk image, database, volume, image or container was
deleted. No force-kill of the VM or storage reset was performed.

Receipts: [docker-final-status.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/docker-final-status.json),
[docker-desktop-restart.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/docker-desktop-restart.json),
[docker-graceful-termination.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/docker-graceful-termination.json).
Earlier diagnostics and normal quit/start receipts are alongside them.

## Verification and Stop

Protected tracked and framework-file hashes match the before-cleanup baseline.
A2/A3 non-cache hashes also match. git status --short records the existing dirty
worktree plus this task's reports/audit utilities. git diff --check PASS;
git fsck --full PASS. No framework functional source was intentionally modified.

[Final repository verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/safe-disk-recovery-20260908/final-repository-verification.json)
contains the command results. Per-category repository verification receipts are
also preserved. No filesystem corruption was reported; protected macOS access
errors were recorded without bypassing permissions.

The 20 GB target remains unmet. Cleanup stopped short of broader application-data,
persistent-volume or evidence removal. The next recovery step requires manual
attention to Docker Desktop's remaining backend, or a normal macOS restart after
saving work. Docker usage must be inventoried once responsive before choosing any
builder-cache cleanup.

Basic container smoke and restore proofs were NOT_RUN because the daemon prerequisite
failed. No customer E2E or new generation is recommended/executed at this state.

## Required Summary

Category recovery figures below mean allocated cache/output bytes removed, not
separately attributable physical free-space gains. The total is the actual observed
filesystem gain.

```text
Free Space Before = 316.25 MiB
Free Space After = 12.96 GiB (13.91 GB)
Total Space Recovered = 12.65 GiB (13.58 GB)
Source Code Deleted = NO
Git History Modified = NO
Historical Canonical Evidence Deleted = NO
Unknown Docker Volumes Deleted = NO
Active Codex Python Runtime Deleted = NO
Framework Functional Changes = 0
Temporary Files Recovered = 98.77 MiB
Project Build Outputs Recovered = 1.28 GiB
Node/NPM Cache Recovered = 1.96 GiB
Maven Cache/Outputs Recovered = 4.93 GiB
Playwright/Browser Cache Recovered = 0
Codex Obsolete Cache Recovered = 0
Docker Build Cache Recovered = 0
Docker Images Recovered = 0
Docker Containers/Networks Recovered = 0
Docker Volumes Recovered = 0
Benchmark Transient Runtime Artifacts Recovered = 5.78 GiB
Other Package Download Cache Recovered = 0.65 GiB
Docker Daemon Responsive Before = NO
Docker Daemon Responsive After = NO
docker info = FAIL
Basic Container Smoke = NOT_RUN
Docker Environment Recovered = NO
Restore Proofs = NOT_RUN
```

SAFE DISK CLEANUP + DOCKER RECOVERY INCOMPLETE
