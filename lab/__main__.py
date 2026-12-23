"""``python -m lab`` — start the eleven sites and the console."""

from __future__ import annotations

import argparse
import time

from . import config as cfg
from .server import LabServer


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m lab", description="Run the Site Change Sandbox: eleven test sites and a console."
    )
    parser.add_argument("--config", default=str(cfg.DEFAULT_PATH), help="settings file (default: lab.toml)")
    parser.add_argument("--seed", help="data and schedule seed (overrides the settings file)")
    parser.add_argument("--start", action="store_true", help="start the experiment clock right away")
    args = parser.parse_args(argv)

    config = cfg.load(args.config)
    if args.seed:
        config = config.replace(seed=args.seed)
    server = LabServer(config)
    server.start()
    if args.start:
        server.clock.start()
    print(f"console  {server.console_url}")
    for name, url in server.site_urls.items():
        print(f"{name:<8} {url}")
    print("clock    " + ("started" if args.start else "waiting (POST /start on the console)"))
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
