"""Equivalent migrated fixture; only binding mechanics differ from the counter."""
import json
import shutil
from pathlib import Path

from revalidation_fixture import create_fixture, LocalRuntime, FIXTURES, write_json
from adapter_runtime import ExecutionContext, freeze_bindings as native_freeze_bindings
from artifact_compatibility import binding_dependencies
from freeze import file_hash


def freeze_bindings(module, plan, output, context, timeout=180):
    """Fixture modules are freshly authored against this test's current contract."""
    return native_freeze_bindings(module, plan, output, context, timeout,
        authored_against=binding_dependencies(plan, context.workspace, getattr(context.runtime, 'config', None)))


def migrate(customer, context, output, module_source=None):
    folder = Path(context).parent
    for name in ['api-adapter.py', 'browser-adapter.cjs', 'reset.py']:
        (folder / name).unlink()
    module = folder / 'bindings.cjs'
    if module_source is None:
        shutil.copyfile(FIXTURES / 'counter-bindings.cjs', module)
    else:
        module.write_text(module_source)
    config = json.loads(Path(context).read_text())
    runtime = LocalRuntime(customer, output / 'runtime', config['runtime'], 15)
    try:
        runtime.start()
        for name in ['api.json', 'browser.json', 'state.json', 'visual.json']:
            (folder / name).unlink()
        receipt = freeze_bindings(module, json.loads((folder / 'plan.json').read_text()), output / 'freeze', ExecutionContext.from_runtime(runtime), 15)
    finally:
        runtime.cleanup()
    return receipt
