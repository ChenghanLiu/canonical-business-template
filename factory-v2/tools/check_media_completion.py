"""One neutral fixture, two test-only layouts, persistent desktop-only evidence."""
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
from factory.media_completion import complete_media
from factory.process import write_json
from test_finishing import accepted
from test_media_completion import fixture, requests

output = Path(sys.argv[1]).resolve()
output.mkdir(parents=True, exist_ok=False)
os.environ['npm_config_offline'] = 'true'
results = []
for profile in ('list', 'grid'):
    folder = output / profile
    source = fixture(folder, profile)
    proof = dict(accepted(), output=str(source), controlledFixture=True)
    result = complete_media(source, proof, requests(), folder / 'completion',
                            'frontend/smoke/media-desktop.mjs', enabled=True)
    results.append(dict(profile=profile, **result))
    write_json(output / 'result.json', {'ok': all(row['status'] == 'COMPLETED' for row in results),
        'controlledFixture': True, 'realProviderCalls': 0, 'customerGenerations': 0, 'results': results})
    print(profile, result['status'], result.get('error', ''))
    if result['status'] != 'COMPLETED':
        raise SystemExit(1)
