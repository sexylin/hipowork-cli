"""岗位库概览：在招岗位总数 / 各类别数量 / 各城市数量（对应 MCP 工具 jobs_meta）。

用法：
  hipo jobs-meta
  hipo jobs-meta --json
"""
from __future__ import annotations

import argparse
import sys

from hipo_auth import TokenStore, require_py310
from hipo_mcp_tools import McpCallError, jobs_meta, print_json, print_meta_result


def main() -> int:
    require_py310()
    parser = argparse.ArgumentParser(description="岗位库概览（类别 / 城市统计）")
    parser.add_argument("--json", action="store_true", help="输出原始 JSON")
    parser.add_argument("--account", default=None, help="账户 ID（默认账户）")
    parser.add_argument("--file", default=None, help="token 仓库文件路径")
    args = parser.parse_args()

    store = TokenStore(args.file)
    try:
        data = jobs_meta(store=store, account_id=args.account)
    except McpCallError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print_json(data)
        return 0
    print_meta_result(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
