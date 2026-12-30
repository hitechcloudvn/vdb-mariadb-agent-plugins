<p align="center"><img src="docs/presentation/images/banner-vi.png" alt="Plugin vDB MariaDB cho coding agent: Một plugin đưa máy chủ MCP chỉ đọc và bốn skill vDB MariaDB vào năm coding agent"></p>

# Plugin vDB MariaDB cho coding agent

[English](README.md) · **Tiếng Việt**

Kho plugin cho Claude Code và Codex, kèm cấu hình có sẵn cho Cursor, VS Code và OpenCode. Plugin `vdb-mariadb` khởi động máy chủ chỉ đọc [vdb-mariadb-mcp](https://github.com/hitechcloudvn/vdb-mariadb-mcp) bằng `uvx` và thêm bốn skill về HiTechCloud vDB MariaDB. Hãy cài song song với [MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) chính thức (GPL-2.0); kho này không fork, đổi tên hay sao chép các plugin đó.

> Dự án độc lập của HiTechCloud. Không phải sản phẩm chính thức của, và không được MariaDB Foundation hay MariaDB plc bảo trợ. MariaDB là nhãn hiệu của MariaDB plc / MariaDB Foundation.

**Showcase**: [tính năng, luồng xử lý, thành phần](docs/presentation/SHOWCASE.vi.md) · **Bài giới thiệu**: [PowerPoint](docs/presentation/vdb-mariadb-agent-plugins-vi.pptx), [PDF](docs/presentation/vdb-mariadb-agent-plugins-vi.pdf)

<p align="center"><img src="docs/presentation/images/features-vi.png" alt="Cài xong bạn có gì: Hai marketplace; Máy chủ MCP chỉ đọc; Bốn skill về vDB; Cấu hình cho ba công cụ khác; Nguồn được ghim; Thử trên ba hệ điều hành"></p>

## Cách hoạt động

<p align="center"><img src="docs/presentation/images/flow-vi.png" alt="Đặt biến kết nối → Lưu mật khẩu → Cài plugin → Agent bật máy chủ → Công cụ trả lời"></p>

## Plugin gồm những gì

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

* [uv](https://docs.astral.sh/uv/) (`uvx` có trong `PATH`) và Python 3.11 trở lên để chạy máy chủ MCP.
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

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml)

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

## Tài liệu dự án

[Giấy phép](LICENSE) · [Thông báo pháp lý](NOTICE) · [Chính sách bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Hỗ trợ](SUPPORT.md) · [Nhật ký thay đổi](CHANGELOG.md)
