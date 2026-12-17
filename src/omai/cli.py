"""Command-line entry point: ``uv run omai <command> ...``.

Each feature module exposes ``register(subparsers)``; keep this file thin.
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="omai", description="ondevice-med-ai research tooling")
    sub = parser.add_subparsers(dest="command", required=True)

    from . import envinfo, fetch, report, runner
    from .external import gritworks
    from .scoring import cli as scoring_cli
    from .scoring import fragility
    from .synth import cli as synth_cli

    envinfo.register(sub)
    synth_cli.register(sub)
    scoring_cli.register(sub)
    fragility.register(sub)
    report.register(sub)
    fetch.register(sub)
    runner.register(sub)
    gritworks.register(sub)

    args = parser.parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
