"""通过 MCP 协议调用 HiPo Work MCP 服务器的工具（search_jobs / jobs_meta）。

为什么不直接调 REST：
  岗位检索（search_jobs / jobs_meta）只暴露在 MCP 服务器上（内部接口
  需要 MCP_INTERNAL_SECRET，不能给终端用户）。CLI 用已保存的 OAuth
  token 走 MCP 会话调用，与 Agent 客户端用的是同一个入口、同样的权限。

依赖：mcp SDK（requirements.txt 已有）
"""
from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from hipo_auth import DEFAULT_MCP_URL, TokenStore, require_py310


class McpCallError(Exception):
    """MCP 工具调用失败（带友好提示）。"""


def _build_session_parts(store: TokenStore, client_name: str = "hipowork-cli",
                         account_id: str | None = None):
    """构造 (http_client, oauth) —— 复用本地 token 仓库里的 access/refresh。

    复用 hipo_e2e.py 的 _Storage 适配方式：token 已由 `hipo authorize` 落盘，
    这里的 OAuthClientProvider 只负责在过期时用 refresh_token 自动刷新。
    """
    import httpx2
    from mcp.client.auth import OAuthClientProvider
    from mcp.shared.auth import OAuthClientMetadata

    class _Storage:
        async def get_tokens(self):
            d = store.tokens(account_id)
            if not d:
                return None
            from mcp.server.auth.provider import OAuthToken
            return OAuthToken.model_validate(d)

        async def set_tokens(self, tokens):
            if hasattr(tokens, "model_dump"):
                tokens = tokens.model_dump(mode="json")
            store.save_tokens(dict(tokens), account_id=account_id)
            return None

        async def get_client_info(self):
            d = store.client_info(account_id)
            if not d:
                return None
            from mcp.server.auth.provider import OAuthClientInformationFull
            return OAuthClientInformationFull.model_validate(d)

        async def set_client_info(self, client_info):
            if hasattr(client_info, "model_dump"):
                client_info = client_info.model_dump(mode="json")
            store.save_tokens({}, dict(client_info), account_id=account_id)
            return None

    metadata = OAuthClientMetadata(
        client_name=client_name,
        redirect_uris=["http://127.0.0.1:8765/callback"],
        token_endpoint_auth_method="none",
        grant_types=["authorization_code", "refresh_token"],
        response_types=["code"],
        scope="profile candidate:read employer:read",
    )
    oauth = OAuthClientProvider(
        server_url=DEFAULT_MCP_URL,
        client_metadata=metadata,
        storage=_Storage(),
    )
    return httpx2, oauth


def call_tool(name: str, arguments: dict[str, Any] | None = None,
              store: TokenStore | None = None,
              account_id: str | None = None) -> dict:
    """同步调用 MCP 工具，返回解析成 dict 的结果。

    服务端工具的返回是 JSON 字符串（json.dumps(...)），这里统一解析为 dict；
    如果是非 JSON 文本，则返回 {"text": ...}。
    """
    require_py310()
    store = store or TokenStore()
    if not store.exists():
        raise McpCallError("未找到 token 仓库，请先运行 hipo authorize 完成授权。")

    async def _run() -> dict:
        import httpx2
        from mcp import ClientSession
        from mcp.client.streamable_http import streamable_http_client, create_mcp_http_client

        _, oauth = _build_session_parts(store, client_name=f"hipowork-cli-{name}",
                                       account_id=account_id)
        async with create_mcp_http_client(auth=oauth, timeout=httpx2.Timeout(30.0, read=120.0)) as http_client:
            async with streamable_http_client(DEFAULT_MCP_URL, http_client=http_client) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    res = await session.call_tool(name, arguments or {})
                    return _extract_payload(res)

    try:
        return asyncio.run(_run())
    except McpCallError:
        raise
    except Exception as exc:  # noqa: BLE001
        msg = str(exc)
        if "401" in msg or "Unauthorized" in msg:
            raise McpCallError("OAuth 授权无效或已过期，请重新运行 hipo authorize。") from exc
        raise McpCallError(f"调用 MCP 工具 {name} 失败: {type(exc).__name__}: {msg[:300]}") from exc


def _extract_payload(res) -> dict:
    """从 mcp CallToolResult 里取出 JSON / 文本。"""
    # mcp SDK：res.content 是 [TextContent(text=...), ...]；isError 表示工具报错
    texts = []
    for item in getattr(res, "content", []) or []:
        t = getattr(item, "text", None)
        if t:
            texts.append(t)
    text = "\n".join(texts).strip()
    if getattr(res, "isError", False):
        raise McpCallError(text or "工具返回错误")
    if not text:
        return {}
    try:
        return json.loads(text)
    except Exception:
        return {"text": text}


# ══════════════════════════════════════════
# 高层封装（对应 MCP 工具）
# ══════════════════════════════════════════

def search_jobs(city: str = "", province: str = "", role: str = "",
                keyword: str = "", limit: int = 50,
                store: TokenStore | None = None,
                account_id: str | None = None) -> dict:
    """按城市 / 岗位类别 / 专科关键词检索在招岗位（MCP 工具 search_jobs）。"""
    args: dict[str, Any] = {}
    if city:
        args["city"] = city
    if province:
        args["province"] = province
    if role:
        args["role"] = role
    if keyword:
        args["keyword"] = keyword
    if limit:
        args["limit"] = int(limit)
    return call_tool("search_jobs", args, store=store, account_id=account_id)


def jobs_meta(store: TokenStore | None = None,
              account_id: str | None = None) -> dict:
    """岗位库概览：总数 / roleCounts / cityCounts（MCP 工具 jobs_meta）。"""
    return call_tool("jobs_meta", {}, store=store, account_id=account_id)


# ══════════════════════════════════════════
# 终端输出美化
# ══════════════════════════════════════════

def print_json(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def print_job(job: dict, indent: str = "  ") -> None:
    """渲染单条岗位（search_jobs 返回的 items 元素）。"""
    title = job.get("title") or "?"
    company = job.get("company") or ""
    cities = " / ".join(job.get("cities") or [])
    roles = " / ".join(job.get("jobRoles") or [])
    print(f"{indent}• {title}")
    meta = []
    if company:
        meta.append(company)
    if cities:
        meta.append(f"📍 {cities}")
    if roles:
        meta.append(roles)
    if job.get("education"):
        meta.append(job["education"])
    if job.get("headcount"):
        meta.append(f"{job['headcount']} 人")
    if job.get("deadline"):
        meta.append(f"截止 {str(job['deadline'])[:10]}")
    if meta:
        print(f"{indent}  {' · '.join(meta)}")
    if job.get("sourceUrl"):
        print(f"{indent}  {job['sourceUrl']}")
    print()


def print_search_result(data: dict) -> None:
    """渲染 search_jobs 的结果，含免费/订阅提示。"""
    total = data.get("total")
    items = data.get("items") or []
    subscribed = data.get("subscribed")

    print(f"\n📋 匹配到 {total} 个在招岗位（本次返回 {len(items)} 条）")
    if subscribed:
        print("   ✅ 已订阅：返回全部匹配岗位")
    else:
        print("   🔒 未订阅：仅显示前 3 条")
    print()

    if not items:
        print("  暂无匹配岗位。试试放宽条件（城市 / 类别）。")
        return
    for j in items:
        print_job(j)

    paywall = data.get("paywall") or {}
    if paywall:
        print("─" * 50)
        print(f"🔒 {paywall.get('message') or '未订阅用户仅可查看前 3 条'}")
        if paywall.get("subscribeUrl"):
            print(f"   订阅入口: {paywall['subscribeUrl']}")
    truncated = data.get("truncatedMessage")
    if truncated:
        print(f"ℹ️  {truncated}")


def print_meta_result(data: dict) -> None:
    """渲染 jobs_meta 的结果。"""
    print(f"\n📊 岗位库概览（{data.get('today') or ''}）")
    print(f"  在招岗位总数: {data.get('total', 0)}")

    roles = data.get("roleCounts") or {}
    if roles:
        print("\n  按岗位类别（前 20）:")
        for role, n in sorted(roles.items(), key=lambda kv: kv[1], reverse=True)[:20]:
            print(f"    {role}: {n}")

    cities = data.get("cityCounts") or {}
    if cities:
        print("\n  按城市（前 20）:")
        for c, n in sorted(cities.items(), key=lambda kv: kv[1], reverse=True)[:20]:
            print(f"    {c}: {n}")
    if data.get("cityCountsNote"):
        print(f"\n  {data['cityCountsNote']}")
