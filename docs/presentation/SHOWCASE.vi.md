<p align="center"><img src="images/banner-vi.png" alt="Plugin vDB MariaDB cho coding agent"></p>

# Showcase: Plugin vDB MariaDB cho coding agent

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Một plugin đưa máy chủ MCP chỉ đọc và bốn skill vDB MariaDB vào năm coding agent.

Tải về: [PowerPoint](vdb-mariadb-agent-plugins-vi.pptx) · [PDF](vdb-mariadb-agent-plugins-vi.pdf)

## Agent nào cũng dùng chung một cấu hình

| Trước đây | Với dự án này |
| --- | --- |
| Mỗi lập trình viên tự viết cấu hình MCP | Hai lệnh cài trong Claude Code hoặc Codex, một tệp cho Cursor hoặc VS Code |
| Mật khẩu database nằm trong tệp cấu hình JSON | Mật khẩu lưu trong keyring của hệ điều hành bằng set-password |
| Bản sao skill giữa các agent dần khác nhau | CI báo lỗi khi bản sao khác với commit vdb-mariadb-agent-kit đã ghim |

## Cài xong bạn có gì

<img src="images/features-vi.png" alt="Hai marketplace; Máy chủ MCP chỉ đọc; Bốn skill về vDB; Cấu hình cho ba công cụ khác; Nguồn được ghim; Thử trên ba hệ điều hành">

## Plugin kết nối tới database thế nào

<img src="images/flow-vi.png" alt="Đặt biến kết nối → Lưu mật khẩu → Cài plugin → Agent bật máy chủ → Công cụ trả lời">

## Mỗi agent lấy tệp ở đâu

| Thành phần | Nhiệm vụ |
| --- | --- |
| claude/vdb-mariadb | Plugin Claude Code: manifest, .mcp.json, skill |
| codex/vdb-mariadb | Plugin Codex, có chuyển tiếp các biến VDB_MARIADB_* |
| cursor/, vscode/ | Tệp cấu hình MCP cho từng trình soạn thảo |
| opencode/ | Cấu hình MCP và một bản sao các skill |
| schemas/ | JSON Schema mà CI dùng để kiểm mọi manifest |
| scripts/ | Đồng bộ skill, kiểm manifest và chạy thử MCP |

## Cài cho agent của bạn

1. Cài uv và tạo tài khoản database quyền tối thiểu
2. Đặt VDB_MARIADB_HOST, VDB_MARIADB_USER và VDB_MARIADB_DATABASE
3. Lưu mật khẩu vào keyring rồi chạy hai lệnh cài đặt

```bash
# Claude Code
/plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins
/plugin install vdb-mariadb@hitechcloud-vdb

# Codex
codex plugin marketplace add \
  hitechcloudvn/vdb-mariadb-agent-plugins
codex plugin add vdb-mariadb@hitechcloud-vdb
```

## Trước khi cài

- **Bắt buộc có uv.** uvx phải nằm trong PATH. Máy chủ MCP cần Python 3.11 trở lên
- **Không phải trình chạy SQL.** SQL tổng quát và duyệt schema vẫn dùng máy chủ mariadb-shell chính thức
- **Không sửa skill ở đây.** Skill được sửa trong vdb-mariadb-agent-kit rồi chép sang bằng script

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](vdb-mariadb-agent-plugins-vi.pdf)
