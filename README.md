# 接力 MemFlow · 微信项目

把自己获准导出的微信群聊按日期保存在本机。需要整理项目时，选一批消息交给 DeepSeek Harness（DSH）分析。工作台把待办、任务书和工作线连回消息编号，方便逐条核对。

**Windows 10 / 11　·　v1.0.0　·　[先读我](先读我.txt)　·　[微信导出指南](skills/wechat-export-guide/操作说明.md)　·　[常见问题](docs/常见问题.md)**

## 三步试用

1. 从 GitHub Releases 下载版本 ZIP 或接收原始 ZIP，全部解压至长期保留的目录。启动一次 [DSH 桌面版](https://www.deepseek.com/harness)，再从托盘完全退出。
2. 双击“安装插件.cmd”，成功后重启 DSH。双击“打开接力.cmd”，点“体验虚构示例”。示例无需模型凭据。
3. 在已配置对话模型的 DSH 新对话中问“请使用接力微信项目，查一下读书会有哪些分工需要我核对，并给我任务链接”。预期能看到“更新报名表”。在工作台选择“由我跟进”，再次询问即可看到个人状态变化。

## 接入自己的群

先按[微信导出指南](skills/wechat-export-guide/操作说明.md)准备文件。工作台中选择“导入群聊”，检查群标识、本人身份、日期和消息数量。确认后接力将文件写入独立的本机项目。再次导入可补充消息和附件。[支持字段与文件限制](docs/导入格式.md)中提供了可核对的示例。

工作台“分析”会先预览时间、条数和模型地址。确认后，DSH 命令行接收替换成员名后的文字、时间、编号和项目已有的任务摘要、事件。文字可能仍含个人信息。整理任务书、工作线和每日变化可能需要多次模型请求并产生费用。原始附件留在本机。后续批次由用户重新确认。

## 组件和依赖

| 入口 | 作用 |
| --- | --- |
| launcher.py 和四个中文命令脚本 | 使用 DSH 自带 Python 或本机 Python 3.11 以上版本。仅用标准库。安装和卸载通过 DSH 桌面插件管理完成 |
| index.mjs、cordis.patch.yml、skills | 注册 memflow-wechat 和 wechat-export-guide 两个技能以及 mfwechat 工具服务 |
| plugin/server.py | 通过 MCP 协议向 DSH 提供六个工具，用于查询状态、待办、任务、变更预览、核对回执和可选的项目记忆 |
| relay/sources、relay/store | 预览及导入 JSON、ZIP 和附件。按本人和群标识分库，保存在 %LOCALAPPDATA%\MemFlow-WeChat |
| relay/service、web | 本机网页，默认地址为 http://127.0.0.1:17869/ 。浏览器关闭后可继续使用任务链接 |
| relay/runner.py、relay/analysis、contracts | 使用独立临时目录运行 DSH headless 命令行，通过标准输入交付本次资料。检查工具限制、输出结构和证据编号 |
| relay/domain、relay/privacy、relay/memory | 保存任务版本和本人核对记录，处理常见隐私字段。MemoraX 默认关闭，按项目另行启用和主动同步 |

导入和浏览只做本机处理。DSH 对话查询可能将返回的项目名称、摘要和待办交给对话模型。模型提供方或 DSH 可能保留请求记录。命令行分析另需用户配置 DEEPSEEK_API_KEY，详见[先读我](先读我.txt)。可选服务由使用者自行开通。包内只含程序、说明和虚构数据。

## 退出和更新

双击“退出接力.cmd”停止工作台。完全退出 DSH 后双击“卸载插件.cmd”，项目库保留。换目录前先从原目录卸载。本版的验证范围见[版本说明](docs/版本说明.md)。
