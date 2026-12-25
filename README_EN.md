# hipowork-cli

<div align="center">

# HiPo Work CLI

### Public-sector job information aggregation and subscription tools

[![PyPI](https://img.shields.io/pypi/v/hipowork-cli?color=blue)](https://pypi.org/project/hipowork-cli/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![OAuth 2.0](https://img.shields.io/badge/Auth-OAuth2.0-green)](https://oauth.net/2/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[中文文档](README.md) · [English](README_EN.md)

**Official Website:** [https://hipowork.com](https://hipowork.com)  
**Remote MCP Endpoint:** `https://mcp.hipowork.com/mcp`  
**API Endpoint:** `https://api.hipowork.com`

</div>

---

## 🌟 Platform Positioning

HiPo Work is a **public-sector job information aggregation and retrieval tool** covering public institutions, civil service, teaching, and healthcare roles.

- **Aggregate public announcements**: It continuously organizes recruitment notices published on official employer websites into structured fields such as role, employer, location, category, headcount, education, deadline, and the original announcement URL.
- **Filter and subscribe**: Users can filter by city, category, and specialization, then receive email reminders for newly published matching announcements.
- **Compliance boundary**: It does not provide employment-agency services, career guidance, or resume submission services, and it does not participate in any recruitment or selection process. The original employer announcement always prevails.

---

## 🔗 Ecosystem & Public Repositories

HiPo Work delivers a complete Agent-native recruitment ecosystem, spanning CLI tools, remote MCP services, and a modern web portal:

| Project / Platform | Link | Description |
|---|---|---|
| **Official Website** | [hipowork.com](https://hipowork.com) | Public-sector job aggregation and subscription tool |
| **hipowork-cli** (This Repo) | [github.com/sexylin/hipowork-cli](https://github.com/sexylin/hipowork-cli) | Client CLI toolkit (PyPI: `pip install hipowork-cli`), providing `hipo` and `hipowork-cli` entrypoints |
| **hipo-mcp** | [github.com/sexylin/hipo-mcp](https://github.com/sexylin/hipo-mcp) | Remote MCP server implementing Model Context Protocol with OAuth 2.0 (PKCE) |
| **MCP Registry** | `io.github.sexylin/hipo-work` | Officially registered MCP coordinates on the Model Context Protocol Registry |

---

## 📦 Installation

```bash
# Install from PyPI (Recommended, Python 3.10+ required)
pip install hipowork-cli
```

After installation, both `hipo` and `hipowork-cli` are available as equivalent commands in your shell.

---

## 🚀 Quick Start

### 1. Login & Authorization

```bash
# Candidate login (displays standard instructions in terminal and completes email verification in browser)
hipowork-cli login --role candidate     # or: hipo login --role candidate

# Employer login
hipowork-cli login --role employer
```

> **Tips**:
> - First-time authorization requires completing email verification code login in the browser. If you are already logged in to the HiPo Work web portal ([hipowork.com](https://hipowork.com)), the authorization screen directly shows **"Authorize"**, allowing one-click approval without re-entering verification codes.
> - Once authorized, tokens are automatically refreshed and persisted securely in `~/.hipo_mcp_tokens.json` (mode `0600`). No manual maintenance required.
> - Successful CLI login automatically opens the Web Handoff page directly into your corresponding profile dashboard.

### 2. Status Check & Account Management

```bash
hipo status          # View current identity, token validity, and scope permissions
hipo refresh         # Force rotate Access Token
hipo accounts list   # List saved accounts (supports seamless switching between multiple emails and roles)
```

### 3. Everyday Usage

```bash
# Search open jobs by city
hipo search-jobs --city 成都

# By city + job category
hipo search-jobs --city 成都 --role 中小学教师

# By province + category + specialty keyword
hipo search-jobs --province 四川 --role 临床医师 --keyword 心内科

# See which categories / cities are available
hipo jobs-meta
```

---

## 📋 Command Reference

### Authentication & Credentials
| Command | Description |
|---|---|
| `hipowork-cli login --role candidate/employer` | Unified login entrypoint (prints formatted instructions and opens browser authorization) |
| `hipo authorize --role candidate/employer` | OAuth authorization (`login` alias, PKCE + email verification) |
| `hipo status` | Inspect current token status, role, permissions, and expiration time |
| `hipo refresh` | Force refresh Access Token |
| `hipo token-sync [--refresh]` | Export token in Base64 format for web frontend debugging |
| `hipo accounts list/current/switch/delete` | Multi-account management (isolated storage across multiple roles and emails) |

### Job Search
| Command | Description |
|---|---|
| `hipo search-jobs [--city 成都] [--province 四川] [--role 中小学教师] [--keyword 心内科] [--limit 50] [--json]` | **Search open jobs by city + job category** (MCP tool `search_jobs`). Returns `total`, `subscribed`, `items` (title / company / city / province / job category / education / headcount / publish & deadline dates / original announcement link) |
| `hipo jobs-meta [--json]` | Job pool overview: total open jobs, counts by category (`roleCounts`), counts by city (`cityCounts`, top 60). MCP tool `jobs_meta` |

> **Free vs. Subscriber**: unsubscribed users only get the **first 3 results** (with a subscription hint); subscribed users (active membership / active similar-jobs subscription) get all matching jobs (up to `--limit`, max 200).
>
> Same backend capability as the [hipo-mcp](https://github.com/sexylin/hipo-mcp) `search_jobs` / `jobs_meta` tools — the CLI calls them via the MCP protocol using the local OAuth token.

### Operations & End-to-End Diagnostics
| Command | Description |
|---|---|
| `hipo healthcheck` | Health diagnostics: checks API / MCP / OAuth metadata connectivity |
| `hipo e2e` | Full end-to-end smoke test: token verification → REST /auth/me → MCP session → `search_jobs` call |

> Add `--help` to any command to view available options. Most commands support `--json` output for easy integration into automated scripts and agents.

---

## 🧪 Usage Examples

```bash
# 1) Authorize
hipo login

# 2) See available cities and categories
hipo jobs-meta

# 3) Search primary/secondary school teacher jobs in Chengdu
hipo search-jobs --city 成都 --role 中小学教师

# 4) Search cardiologist jobs nationwide (JSON output)
hipo search-jobs --role 临床医师 --keyword 心内科 --json
```

---

## 🛠️ Local Development & Testing

```bash
git clone git@github.com:sexylin/hipowork-cli.git
cd hipowork-cli

python3 -m venv .venv
.venv/bin/pip install -e .

# Run full test suite
.venv/bin/python -m unittest discover -s tests
```

---

## 📄 License

Open-sourced under the [MIT License](LICENSE).
