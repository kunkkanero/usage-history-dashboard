# Usage History Dashboard

本地优先的个人用量与复盘可视化仪表盘。它不扫描微信/QQ原始数据库，不做截图内容识别，也不上传数据；只读取你已经生成的脱敏摘要 JSON。

## 功能

- 每日/每周活动时长趋势
- ManicTime 分类占比
- QQ/微信本人消息与 Ditto 粘贴曲线
- 逐日活动强度热力表
- 指定日期范围筛选
- 本地复盘报告列表
- 本地 HTTP 服务，默认只监听 `127.0.0.1`

## 快速运行

```powershell
python -m pip install -r requirements.txt
python run.py
```

浏览器会自动打开 `http://127.0.0.1:<port>`。

## 打包 EXE

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
```

生成位置：`dist/UsageHistoryDashboard/UsageHistoryDashboard.exe`。

## 数据源格式

当前版本支持以下脱敏摘要结构：

| 配置项 | 结构 |
|---|---|
| `manictime_daily` | `{ "YYYY-MM-DD": { "hours": number, "categories": {}, "top_processes": [] } }` |
| `qq_summary` | `{ "daily": { "YYYY-MM-DD": { "self": n, "messages": n } } }` |
| `wechat_summary` | `{ "daily": { "YYYY-MM-DD": { "self": n, "messages": n } } }` |
| `ditto_summary` | `{ "daily": { "YYYY-MM-DD": { "count": n } } }` |
| `reports_dir` | 任意包含 Markdown 报告的目录 |

点击右上角「数据源」，填入路径并保存；配置保存在应用目录的 `workspace.json`。

## 打包后的数据位置

PyInstaller onedir 版会把 `workspace.json` 写在 exe 同级的 `_internal/app/workspace.json`。建议把发行包放到固定目录，避免 Windows 临时目录导致配置丢失。

## 隐私原则

- 只读取摘要 JSON，不读取 QQ/微信原始数据库。
- 不做 ManicTime 截图内容识别。
- 不上传本地数据。
- 不内置平台凭据或自动登录。

## License

MIT

## 开源发布

仓库：[kunkkanero/usage-history-dashboard](https://github.com/kunkkanero/usage-history-dashboard)

