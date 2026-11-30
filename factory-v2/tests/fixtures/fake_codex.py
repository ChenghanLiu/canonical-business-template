"""Controlled subprocess fixture. Never invokes a provider."""
import json
from pathlib import Path
import sys
import time
import subprocess

cwd = Path.cwd()
settings = json.loads((cwd / 'fake-settings.json').read_text())
calls = cwd / 'fake-calls.json'
history = json.loads(calls.read_text()) if calls.exists() else []
history.append({'args': sys.argv[1:], 'cwd': str(cwd), 'prompt': sys.stdin.read()})
calls.write_text(json.dumps(history))
if any(arg.startswith('model_providers.openai.') for arg in sys.argv):
    print('Error loading config.toml: model_providers contains reserved built-in provider IDs: `openai`.', file=sys.stderr)
    sys.exit(1)
mode = settings.get('modes', ['ok'])[min(len(history) - 1, len(settings.get('modes', ['ok'])) - 1)]
if mode == 'cli-rejected':
    print('Error loading config.toml: model_providers contains reserved built-in provider IDs: `openai`.', file=sys.stderr)
    print('controlled startup output')
    sys.exit(1)
if mode == 'timeout':
    time.sleep(30)
if mode == 'child-timeout':
    subprocess.Popen([sys.executable, '-c', 'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)'])
    time.sleep(30)
if mode in ('transport', 'model', 'semantic', 'quota'):
    messages = {'transport': 'stream disconnected: connection reset',
                'model': 'model not found', 'semantic': 'schema invalid', 'quota': 'quota exceeded'}
    print(json.dumps({'type': 'turn.failed', 'error': {'message': messages[mode]}}))
    sys.exit(1)
if mode == 'tool-error':
    print(json.dumps({'type': 'item.completed', 'item': {'type': 'command_execution',
          'aggregated_output': 'stream disconnected'}}))
    sys.exit(1)
if mode == 'no-completion':
    print('Everything is implemented.')
    sys.exit(0)
if settings.get('edit'):
    (cwd / 'fake-agent-edit.txt').write_text('controlled fixture edit')
print(json.dumps({'type': 'item.completed', 'item': {'type': 'agent_message', 'text': settings.get('text', 'Done')}}))
print(json.dumps({'type': 'turn.completed', **({} if settings.get('noUsage') else {
    'usage': {'input_tokens': 12, 'cached_input_tokens': 3, 'output_tokens': 8}})}))
print(settings.get('stderr', 'controlled diagnostic'), file=sys.stderr)
