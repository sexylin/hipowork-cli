"""按城市 + 岗位类别检索在招岗位（对应 MCP 工具 search_jobs）。

用法：
  hipo search-jobs --city 成都
  hipo search-jobs --city 成都 --role 中小学教师
  hipo search-jobs --province 四川 --role 临床医师 --keyword 心内科
  hipo search-jobs --role 教育类 --limit 100 --json

未订阅用户只能拿到前 3 条（并在输出里提示订阅）；已订阅（有效会员 /
有效同类岗位订阅）返回全部匹配岗位。
"""
from __future__ import annotations

import argparse
import sys

from hipo_auth import TokenStore, require_py310
from hipo_mcp_tools import McpCallError, print_json, print_search_result, search_jobs


def main() -> int:
    require_py310()
    parser = argparse.ArgumentParser(description="按城市 + 岗位类别检索在招岗位")
    parser.add_argument("--city", default="", help="城市（如 成都）")
    parser.add_argument("--province", default="", help="省份（如 四川）")
    parser.add_argument("--role", default="", help="岗位类别或细分（如 中小学教师 / 临床医师 / 教育类）")
    parser.add_argument("--keyword", default="", help="标题关键词 / 专科方向（如 心内科）")
    parser.add_argument("--limit", type=int, default=50, help="最多返回条数（默认 50，最大 200）")
    parser.add_argument("--json", action="store_true", help="输出原始 JSON")
    parser.add_argument("--account", default=None, help="账户 ID（默认账户）")
    parser.add_argument("--file", default=None, help="token 仓库文件路径")
    args = parser.parse_args()

    store = TokenStore(args.file)
    try:
        data = search_jobs(
            city=args.city, province=args.province, role=args.role,
            keyword=args.keyword, limit=args.limit, store=store,
            account_id=args.account,
        )
    except McpCallError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print_json(data)
        return 0
    print_search_result(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
