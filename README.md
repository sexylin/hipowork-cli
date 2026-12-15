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

# 可选：支持本地简历 PDF 文本提取依赖
pip install hipowork-cli[resume]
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
# 求职者：根据简历匹配在招岗位
hipo match-jobs

# 求职者：导入结构化简历并上传本地附件
hipo resume-import --json my_resume.json --attachment my_resume.pdf

# 招聘方：发布招聘岗位
hipo publish-job --json examples/job.example.json

# 招聘方：自然语言搜索候选人
hipo search "成都 5年经验 熟悉Solidity和Go的全栈"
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

### 求职者（Candidate）
| 命令 | 说明 |
|---|---|
| `hipo match-jobs [--json]` | 根据我的简历匹配全平台岗位，输出按匹配度排序的列表及多维度评分 |
| `hipo resume-extract <file.pdf> [--out x.txt]` | 本地提取简历文本（支持 PDF、DOCX、TXT） |
| `hipo resume-validate <resume.json>` | 导入前校验 JSON 结构（包括 duration_months、projects 完整性等） |
| `hipo resume-import --json <resume.json> [--attachment file.pdf]` | **核心推荐**：直接导入本地结构化简历，支持携带原件附件存档 |
| `hipo resume-import --text <resume.txt>` | 传入简历纯文本，走平台后端 AI 服务解析后导入 |

### 招聘方（Employer）
| 命令 | 说明 |
|---|---|
| `hipo company create --name "公司名" [--desc "简介"] [--default]` | 创建企业主体信息（支持设置默认企业） |
| `hipo company set-default <company_id>` | 将指定企业主体设为默认企业 |
| `hipo company list` | 查看当前招聘方名下的所有企业主体列表及默认企业 |
| `hipo publish-job --title x --text "..." [--salary-currency USDT] [--json file]` | 发布招聘需求（支持多币种 CNY/USDT/USD/EUR/GBP/AUD/SGD、结构化条件与面议设置） |
| `hipo close-job <job_id>` | 关闭已发布的职位（关闭后不再被候选人检索或参与匹配） |
| `hipo search "自然语言描述" [--max n]` | 自然语言直接检索候选人人格与经历 |
| `hipo match-candidates --text "..." / --json cond.json / --job <id>` | 结构化多维度候选人匹配（支持技能硬过滤与向量语义检索） |
| `hipo market --keyword python [--industry tech]` | 技能与行业人才市场供需热度分析 |
| `hipo stats` | 平台统计概览（在招职位、人才分布等） |

### 运维与端到端诊断
| 命令 | 说明 |
|---|---|
| `hipo healthcheck` | 一键体检：检查 API / MCP / OAuth metadata / Embedding 全链路连通性 |
| `hipo e2e` | 完整端到端冒烟测试：Token 校验 → REST /auth/me → MCP 会话 → 受保护工具调用 |

> 任意命令均可添加 `--help` 查看完整参数；大部分命令支持 `--json` 输出结构化数据，方便与自动化脚本结合。

---

## 📄 简历导入的最佳实践

### 1. 推荐方式：`--json`（带独立项目经历与原始附件）
使用你本地的 LLM 或 Agent 将简历提炼为结构化 JSON（参考 `examples/resume.example.json`），重点保留：
- **`projects`**：独立作品、开源项目、商业落地专项等（作为一等公民数据独立呈现）；
- **`work_experiences`**：职责、成果、技术栈及精确的 `duration_months`（用于累计工作年限）；
- **`--attachment`**：携带本地原始 PDF/Word 附件，自动上传加密存储并供招聘方预览。

```bash
hipo resume-import --json my_resume.json --attachment my_resume.pdf
```

### 2. 文本解析方式：`--text`
如果你不想手动组织 JSON，也可以直接提取文本由后端 AI 统一解析：
```bash
hipo resume-extract my_resume.pdf --out resume.txt
hipo resume-import --text resume.txt
```

---

## 🛠️ 本地开发与源码运行

```bash
git clone git@github.com:sexylin/hipowork-cli.git
cd hipowork-cli

python3 -m venv .venv
.venv/bin/pip install -e .[resume]

# 运行完整单元测试套件
.venv/bin/python -m unittest discover -s tests
```

---

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。
