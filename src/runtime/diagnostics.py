"""Compatibility-report wrapper retained for older project imports."""

from pathlib import Path

try:
    from .compat_report import collect_report, format_report
except ImportError:
    from compat_report import collect_report, format_report


class RuntimeDiagnostics:
    def __init__(self, prefix=None):
        # Kept for backwards compatibility; the retired Wine prefix is not read.
        self.prefix = Path(prefix) if prefix is not None else None

    def collect(self):
        return format_report(collect_report())

    def save(self, output_path="/tmp/roblox-diagnostics.txt"):
        destination = Path(output_path).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.collect() + "\n", encoding="utf-8")
        return str(destination)
