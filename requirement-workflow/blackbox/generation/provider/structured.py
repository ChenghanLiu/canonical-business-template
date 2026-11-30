"""CLI final-response schema transport, without changing file/code generation."""
from pathlib import Path

from generation.provider.boundary import BoundaryError, CodexCliProvider, assert_under, realpath


class SchemaConstrainedCodexProvider(CodexCliProvider):
    def __init__(self, schema_path, response_path, **kwargs):
        super().__init__(**kwargs)
        self.schema_path = Path(schema_path).absolute()
        self.response_path = Path(response_path).absolute()

    def command(self, customer_workspace):
        workspace = realpath(customer_workspace)
        if (self.schema_path.is_symlink() or not self.schema_path.is_file()
                or workspace == self.schema_path.resolve() or workspace in self.schema_path.resolve().parents):
            raise BoundaryError("Output schema must be an existing protected file outside the writable root.")
        assert_under(self.response_path, workspace, "structured final response")
        if self.response_path.exists() or self.response_path.is_symlink():
            raise BoundaryError("Structured final-response path must be fresh.")
        command = super().command(workspace)
        command[-1:-1] = ["--output-schema", str(self.schema_path),
                          "--output-last-message", str(self.response_path)]
        return command
