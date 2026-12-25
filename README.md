# hipowork-cli

<div align="center">

# 海珀网 HiPo Work CLI

### 事业单位、公务员、教师、医护招聘信息汇总与订阅工具

[![PyPI](https://img.shields.io/pypi/v/hipowork-cli?color=blue)](https://pypi.org/project/hipowork-cli/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![OAuth 2.0](https://img.shields.io/badge/Auth-OAuth2.0-green)](https://oauth.net/2/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[中文文档](README.md) · [English](README_EN.md)

**官网：** [https://hipowork.com](https://hipowork.com)  
**远程 MCP 服务：** `https://mcp.hipowork.com/mcp`  
**API 服务端点：** `https://api.hipowork.com`

</div>

---

## 🌟 平台定位

海珀网（HiPo Work）是事业单位、公务员、教师、医护**招聘信息汇总与检索工具**。

- **汇总公开信息**：持续整理各招聘单位官方网站公开发布的公告，形成岗位、单位、地区、类别、人数、学历、截止日期和原文链接等结构化信息。
- **按条件检索与订阅**：按城市、岗位类别与细分方向筛选，并通过邮件提醒订阅范围内的新公告。
- **合规边界**：不提供职业中介、职业指导或简历代投服务，不参与任何招聘录用环节；所有信息以招聘单位官网原文为准。

---

## 🔗 相关生态与公开仓库

HiPo Work 生态仓库包括命令行工具、MCP 服务和官网前端：

| 项目 / 平台 | 链接 | 说明 |
|------------|------|------|
| **官方网站** | [hipowork.com](https://hipowork.com) | 事业单位、公务员、教师、医护岗位汇总与订阅工具 |
| **hipowork-cli**（本项目） | [github.com/sexylin/hipowork-cli](https://github.com/sexylin/hipowork-cli) | 客户端命令行工具集（PyPI: `pip install hipowork-cli`），提供 `hipo` 与 `hipowork-cli` 终端命令 |
| **hipo-mcp** | [github.com/sexylin/hipo-mcp](https://github.com/sexylin/hipo-mcp) | 远程 MCP 服务端，遵循 Model Context Protocol 标准，支持 OAuth 2.0 (PKCE) |
| **MCP Registry** | `io.github.sexylin/hipo-work` | MCP 官方 Registry 认证注册服务坐标 |

---

## 📦 安装

```bash
# 从 PyPI 安装（推荐，要求 Python 3.10+）
pip install hipowork-cli

```

安装完成后系统提供两个完全等价的命令行入口：`hipo` 与 `hipowork-cli`。

---

## 🚀 快速开始

### 1. 登录与授权

```bash
# 求职者登录（终端将打印标准引导并在浏览器完成邮箱验证）
hipowork-cli login --role candidate     # 或: hipo login --role candidate

# 招聘方登录
hipowork-cli login --role employer
```

> **提示**：
> - 首次授权需要在浏览器完成邮箱验证码登录；如果你已经在 HiPo Work Web 端（[hipowork.com](https://hipowork.com)）登录过，授权页将直接显示**「确认授权」**，一键放行免重复输入验证码。
> - 授权完成后 Token 自动刷新与持久化，存放在本机 `~/.hipo_mcp_tokens.json`（0600 权限），无需手动维护。
> - CLI 授权成功还会自动打开 Web Handoff 页面直接进入对应的 Profile 档案页。

### 2. 状态检查与账户管理

```bash
hipo status          # 查看当前登录身份、Token 有效期与 Scope 权限
hipo refresh         # 强制轮换 Access Token
hipo accounts list   # 查看已登录的多账户（支持多邮箱、多角色随时切换）
```

### 3. 日常使用

```bash
# 按城市查在招岗位
hipo search-jobs --city 成都

# 按城市 + 岗位类别
hipo search-jobs --city 成都 --role 中小学教师

# 按省份 + 类别 + 专科方向
hipo search-jobs --province 四川 --role 临床医师 --keyword 心内科

# 看有哪些类别 / 城市可查
hipo jobs-meta
```

---

## 📋 命令速查表

### 认证与凭据
| 命令 | 说明 |
|---|---|
| `hipowork-cli login --role candidate/employer` | 统一登录入口（打印格式化引导并打开浏览器授权） |
| `hipo authorize --role candidate/employer` | OAuth 授权（login 别名，PKCE + 邮箱验证码） |
| `hipo status` | 查看当前 Token 状态、角色、权限与过期时间 |
| `hipo refresh` | 强制刷新 Access Token |
| `hipo token-sync [--refresh]` | 导出 Token 供浏览器前端调试使用（Base64 格式） |
| `hipo accounts list/current/switch/delete` | 多账户管理（支持多个角色与邮箱多凭据隔离存储） |

### 岗位检索
| 命令 | 说明 |
|---|---|
| `hipo search-jobs [--city 成都] [--province 四川] [--role 中小学教师] [--keyword 心内科] [--limit 50] [--json]` | **按城市 + 岗位类别检索在招岗位**（对应 MCP 工具 `search_jobs`）。返回匹配总数 `total`、`subscribed`（是否已订阅）、`items`（标题 / 招聘单位 / 城市 / 省份 / 岗位类别 / 学历 / 招聘人数 / 发布与截止日期 / 原始公告链接） |
| `hipo jobs-meta [--json]` | 岗位库概览：在招岗位总数、各类别数量（`roleCounts`）、各城市数量（`cityCounts`，返回前 60）。对应 MCP 工具 `jobs_meta` |

> **免费 / 订阅差异**：未订阅用户调用 `search-jobs` 只返回**前 3 条**，并提示订阅；已订阅用户（有效会员 / 有效同类岗位订阅）返回全部匹配岗位（受 `--limit` 限制，最大 200）。
>
> 与 [hipo-mcp](https://github.com/sexylin/hipo-mcp) 的 `search_jobs` / `jobs_meta` 是同一套后端能力，CLI 通过 MCP 协议调用（用本地 OAuth token 鉴权）。

### 运维与端到端诊断
| 命令 | 说明 |
|---|---|
| `hipo healthcheck` | 一键体检：检查 API / MCP / OAuth metadata 全链路连通性 |
| `hipo e2e` | 完整端到端冒烟测试：Token 校验 → REST /auth/me → MCP 会话 → `search_jobs` 调用 |

> 任意命令均可添加 `--help` 查看完整参数；大部分命令支持 `--json` 输出结构化数据，方便与自动化脚本结合。

---

## 🧪 使用示例

```bash
# 1) 授权
hipo login

# 2) 看可查的城市和类别
hipo jobs-meta

# 3) 查成都的中小学教师岗位
hipo search-jobs --city 成都 --role 中小学教师

# 4) 查全国心内科医师岗位（JSON 输出，便于脚本处理）
hipo search-jobs --role 临床医师 --keyword 心内科 --json
```

---

## 🛠️ 本地开发与源码运行

```bash
git clone git@github.com:sexylin/hipowork-cli.git
cd hipowork-cli

python3 -m venv .venv
.venv/bin/pip install -e .

# 运行完整单元测试套件
.venv/bin/python -m unittest discover -s tests
```

---

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。
