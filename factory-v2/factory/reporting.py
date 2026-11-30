"""Run-local attribution receipts; no routing or inferred root-cause analysis."""
from .process import write_json


def finding(result, output, stage, verdict, category, reason, *, blocking=False,
            continued=False, fixer_eligible=False, source_evidence=None, details=None):
    rows = result.setdefault('findings', [])
    path = output / 'attribution' / f'{len(rows) + 1:03}.json'
    row = {'sequence': len(rows) + 1, 'stage': stage, 'verdict': verdict,
           'category': category, 'reason': reason, 'blocking': blocking,
           'executionContinued': continued, 'fixerEligible': fixer_eligible,
           'fixerInvoked': False, 'repairRound': result['repairRounds'],
           'evidence': str(path),
           'sourceEvidence': str(source_evidence) if source_evidence and source_evidence.exists() else None,
           'details': details,
           'continuationReason': 'Safe checks continue' if continued else 'Awaiting existing repair/stop decision'}
    rows.append(row)
    write_json(path, row)
    if (blocking or verdict == 'FAIL') and result.get('firstFailure') is None:
        result['firstFailure'] = row
    return row


def persist_finding(row):
    from pathlib import Path
    write_json(Path(row['evidence']), row)


def finalize(result, output, *, completed, pending):
    result['executionStatus'] = 'INTERRUPTED' if result.get('interrupted') else ('COMPLETED' if completed else 'STOPPED')
    result.setdefault('functionalStatus', 'PASS' if result['status'] == 'PASS' else
                      ('FAIL' if completed else 'NOT VERIFIED'))
    result['architectureStatus'] = result.get('architecture', {}).get('status', 'NOT VERIFIED')
    safety = result.get('completeness', {}).get('safety', {})
    result['securityStatus'] = safety.get('status', 'NOT VERIFIED')
    if result['status'] == 'PASS' and (result['architectureStatus'] == 'NOT VERIFIED' or
                                     safety.get('checks') and safety.get('status') == 'NOT VERIFIED'):
        result['status'] = 'PARTIAL'
    blockers = [r for r in pending if r['stage'] != 'completeness'] or pending
    result['finalBlocker'] = blockers[-1] if result['status'] == 'FAIL' and blockers else None
    result['finalReason'] = (result.get('cleanupError') or result.get('error') or
                             (result['finalBlocker']['reason'] if result['finalBlocker'] else
                              'Safe execution completed; architecture/security limitations remain' if result['status'] == 'PARTIAL'
                              else 'Required native functional gates completed'))
    result.setdefault('firstFailure', None)
    # Observe only after lifecycle/repair decisions; never add to findings or pending.
    try:
        from .media_advisory import advise
        context = {'repairRounds': result['repairRounds']}
        for key in ('productFinisher', 'screenshotGuidedUI'):
            if result.get(key):
                context[key] = {'status': result[key].get('status')}
        advisory = advise(output / 'source', output, context)
        if not isinstance(advisory, dict) or advisory.get('status') not in ('CLEAR', 'FINDINGS', 'NOT VERIFIED'):
            raise ValueError('Invalid advisory result')
        media_lines = ['', '## Media Advisory (Non-blocking)',
                       'Media Advisory: ' + advisory['status'],
                       f"Local media: {advisory.get('mediaFileCount')}; referenced: {advisory.get('referencedLocalMediaCount')}; "
                       f"missing references: {len(advisory.get('missingReferences', []))}; "
                       f"broken runtime images: {len(advisory.get('brokenRuntimeImages', []))}",
                       'Not acceptance, media quality certification or an automatic repair request.',
                       'Evidence: ' + str(output / 'media-advisory.json')]
        for key in ('missingReferences', 'brokenRuntimeImages', 'referenceScreenshots', 'pageObservations'):
            for item in advisory.get(key, [])[:5]:
                media_lines.append('- ' + str(item.get('file') or item.get('page') or item.get('image'))[:240] +
                                   ': ' + str(item.get('observation', ''))[:400] +
                                   ' (evidence: ' + str(item.get('evidence', ''))[:240] + ')')
        for limitation in advisory.get('limitations', [])[:4]:
            media_lines.append('Limitation: ' + str(limitation)[:400])
    except Exception:
        advisory = {'status': 'NOT VERIFIED', 'nonBlocking': True,
                    'limitations': ['Media advisory unavailable; original workflow result preserved']}
        media_lines = ['', 'Media Advisory: NOT VERIFIED (non-blocking; advisory unavailable)']
    result['mediaAdvisory'] = advisory
    lines = ['# Factory V2 Run Result', '', f"Overall: {result['status']}",
             f"Execution: {result['executionStatus']}", f"Functional: {result['functionalStatus']}",
             f"Architecture: {result['architectureStatus']}", f"Security/invariants: {result['securityStatus']}",
             f"Repair rounds: {result['repairRounds']}/2", f"Reason: {result['finalReason']}", '',
             'Missing/non-declared security scope is not security certification. Evidence categories do not infer test-vs-application ownership.', '']
    for label, key in [('First observed failure', 'firstFailure'), ('Final unresolved blocker', 'finalBlocker')]:
        row = result[key]
        lines.append(f"{label}: " + (f"{row['stage']} / {row['category']}: {row['reason']} ({row['evidence']})" if row else 'NONE'))
    for row in result.get('findings', []):
        lines += ['', f"## Observation {row['sequence']}: {row['stage']} / {row['verdict']}",
                  f"{row['category']}: {row['reason']}",
                  f"Continued: {row['executionContinued']}; Fixer eligible/invoked: {row['fixerEligible']}/{row['fixerInvoked']}",
                  f"Execution trust: {row.get('executionTrust', 'Not assessed')}; mode: {row.get('repairMode', 'none')}; repair/revalidation: {row.get('repairResult', 'none')}/{row.get('revalidationResult', 'none')}",
                  f"Decision: {row['continuationReason']}", f"Receipt: {row['evidence']}",
                  f"Source evidence: {row['sourceEvidence'] or 'Unavailable; only the returned result/exception was observed'}"]
    lines += media_lines
    (output / 'REPORT.md').write_text('\n'.join(lines) + '\n')
