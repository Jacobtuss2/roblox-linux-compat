"""Retired Wine-based Roblox Player runner.

Roblox's Hyperion anti-cheat is incompatible with Wine for Roblox Player.
This guard intentionally fails closed so callers cannot mistake a successful
Wine process start for a supported Roblox launch.
"""


class RuntimeRunner:
    def __init__(self, prefix=None):
        self.prefix = prefix

    def launch(self, exe_path=None):
        raise RuntimeError(
            "Roblox Player is blocked on Wine by Hyperion. "
            "This legacy runner is disabled; see docs/setup.md."
        )
