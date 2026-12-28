> [English](README.md) | **Tiếng Việt**

# vdb-mariadb-agent-plugins

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml)

> Dự án độc lập của HiTechCloud. Không phải sản phẩm chính thức của, và không được MariaDB
> Foundation hay MariaDB plc bảo trợ. MariaDB là nhãn hiệu của MariaDB plc / MariaDB Foundation.

Kho plugin cho **[HiTechCloud vDB MariaDB](https://hitechcloud.vn/vdb-mariadb/)** (MariaDB được
quản trị, các phiên bản 11.8 LTS, 11.4 LTS và 10.11 LTS) dành cho Claude Code, Codex, Cursor,
VS Code và OpenCode. Một plugin duy nhất, `vdb-mariadb`, gồm:

* máy chủ MCP chỉ đọc **[vdb-mariadb-mcp](https://github.com/hitechcloudvn/vdb-mariadb-mcp)**
  (gói và id tuỳ chọn đặt hàng, không kèm giá; kiểm tra TLS và quyền; truy vấn tốn nhất; EXPLAIN;
  gợi ý index; trạng thái MariaDB Vector; sức khoẻ replication), chạy bằng `uvx` từ bản phát hành
  trên GitHub;
* bốn **skill** từ [vdb-mariadb-agent-kit](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit):
  `vdb-mariadb-sizing`, `vdb-mariadb-connect`, `vdb-mariadb-ha-backup`,
  `vdb-mariadb-version-compat`.

Plugin này được thiết kế để cài **song song** với
[MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) chính thức (GPL-2.0, MCP
`mariadb-shell` và các skill MariaDB tổng quát). Kho này không fork, đổi tên hay sao chép chúng.
HiTechCloud đang trong quá trình tham gia MariaDB Ecosystem Hub.

## Yêu cầu

* [uv](https://docs.astral.sh/uv/) (`uvx` có trong `PATH`) và Python 3.10 trở lên để chạy máy chủ MCP.
* Một tài khoản vDB riêng, quyền tối thiểu cho agent, ví dụ tạo bằng
  `vdb-agent-kit grants --role readonly --db <app>`.
* Biến môi trường trước khi mở agent:

```sh
export VDB_MARIADB_HOST=<your-vdb-host>       # lấy trong cổng khách hàng https://my.hitechcloud.vn
export VDB_MARIADB_USER=<agent-user>
export VDB_MARIADB_DATABASE=<app>
# tuỳ chọn: VDB_MARIADB_PORT, VDB_MARIADB_SSL_MODE (mặc định verify-full), VDB_MARIADB_SSL_CA
```

Đừng để mật khẩu trong file cấu hình: lưu một lần vào keyring của hệ điều hành.

```sh
uvx --from https://github.com/hitechcloudvn/vdb-mariadb-mcp/releases/download/v0.1.0/vdb_mariadb_mcp-0.1.0-py3-none-any.whl \
  vdb-mariadb-mcp set-password --user <agent-user> --db-host <your-vdb-host>
```

## Cài đặt

### Claude Code

```text
/plugin marketplace add mariadb/ai-plugins                       # MariaDB AI Plugins chính thức
/plugin install dev@mariadb
/plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins  # kho này
/plugin install vdb-mariadb@hitechcloud-vdb
```

### Codex

```sh
codex plugin marketplace add mariadb/ai-plugins
codex plugin add dev@mariadb
codex plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins
codex plugin add vdb-mariadb@hitechcloud-vdb
```

Cấu hình Codex chuyển các biến `VDB_MARIADB_*` (kể cả `VDB_MARIADB_PASSWORD` nếu bạn đặt) cho máy
chủ qua `env_vars`.

### Cursor

Chép [`cursor/mcp.json`](cursor/mcp.json) vào `.cursor/mcp.json` (dự án) hoặc `~/.cursor/mcp.json`
(toàn cục); nếu dùng skill, chép các thư mục trong
[`claude/vdb-mariadb/skills`](claude/vdb-mariadb/skills) vào `.cursor/skills/`.

### VS Code (GitHub Copilot agent mode)

Chép [`vscode/mcp.json`](vscode/mcp.json) vào `.vscode/mcp.json`.

### OpenCode

Gộp [`opencode/opencode.json`](opencode/opencode.json) vào `opencode.json` của bạn và chép
[`opencode/skills/*`](opencode/skills) vào `.opencode/skills/` (dự án) hoặc
`~/.config/opencode/skills/` (toàn cục).

### Kết nối MCP mariadb-shell chính thức

Plugin chính thức tự cấu hình kết nối: chạy `mariadb-shell -- mcp setup` và trỏ tới
`<your-vdb-host>` với TLS và tài khoản quyền tối thiểu (xem skill `vdb-mariadb-connect`).

## Công cụ nào làm gì

| Việc | MariaDB AI Plugins chính thức | Plugin này |
| --- | --- | --- |
| SQL tổng quát, duyệt schema, skill tham khảo MariaDB | có | – |
| Gói vDB, phiên bản (11.8/11.4/10.11) và id tuỳ chọn đặt hàng, không kèm giá | – | `vdb_plans`, `vdb-mariadb-sizing` |
| Xác minh TLS và rà quyền tối thiểu của tài khoản agent | – | `check_connection`, `check_account_privileges` |
| Phân tích hiệu năng chỉ đọc | – | `top_queries`, `explain_query`, `index_suggestions` |
| MariaDB Vector (11.8) và sức khoẻ replication | – | `vector_status`, `replication_status`, `vdb-mariadb-version-compat` |
| Phân định trách nhiệm HA/backup trên vDB | – | `vdb-mariadb-ha-backup` |

## Cấu trúc kho

| Đường dẫn | Nội dung |
| --- | --- |
| `.claude-plugin/marketplace.json` | marketplace Claude Code `hitechcloud-vdb` |
| `claude/vdb-mariadb/` | plugin Claude Code (`.claude-plugin/plugin.json`, `.mcp.json`, `skills/`) |
| `.agents/plugins/marketplace.json` | marketplace Codex `hitechcloud-vdb` |
| `codex/vdb-mariadb/` | plugin Codex (`.codex-plugin/plugin.json`, `.mcp.json`, `skills/`) |
| `cursor/`, `vscode/`, `opencode/` | cấu hình MCP (và skill cho OpenCode) |
| `skills-source.json` | commit agent-kit được ghim, nguồn chép skill |
| `schemas/` | JSON Schema mà CI dùng để kiểm tra mọi manifest |
| `scripts/` | `sync_skills.py`, `validate.py`, `smoke_mcp.py` |

## Phát triển

```sh
pip install -r requirements-ci.txt
python scripts/validate.py          # kiểm tra schema manifest + frontmatter của skill
python scripts/sync_skills.py       # chép skill từ commit agent-kit được ghim
python scripts/sync_skills.py --check
python scripts/smoke_mcp.py         # chạy máy chủ MCP theo từng cấu hình, liệt kê công cụ
pytest
```

Skill được sửa ở vdb-mariadb-agent-kit, không sửa ở đây; CI báo lỗi nếu bản sao khác commit đã ghim.

## Giấy phép

[Apache-2.0](LICENSE) © 2026 HiTechCloud. MariaDB AI Plugins chính thức là dự án riêng theo
GPL-2.0 và không nằm trong kho này.
