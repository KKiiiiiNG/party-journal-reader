import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import requests

from . import Adapter
from .qiushi import Qiushi
from .qunzh import Qunzh, fetch


def main():
    parser = argparse.ArgumentParser(description="单期目录转 JSON，仅输出元数据")
    commands = parser.add_subparsers(dest="source", required=True)
    commands.add_parser("qiushi").add_argument("file", type=Path)
    q = commands.add_parser("qunzh")
    q.add_argument("url")
    q.add_argument("--file", type=Path, help="离线 HTML")
    q.add_argument("--timeout", type=int, default=10, choices=range(1, 61), metavar="秒")
    args = parser.parse_args()
    adapter: Adapter = Qiushi() if args.source == "qiushi" else Qunzh()
    try:
        data = args.file.read_bytes() if args.file else fetch(args.url, args.timeout)
        issue = adapter.parse(data, getattr(args, "url", ""))
    except (OSError, ValueError, requests.RequestException) as exc:
        parser.error(str(exc))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(asdict(issue), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
