# DDNS-Python

### 参考文献： 

1. https://github.com/Mo-Manke/PublicIPUpload
2. https://cloud.tencent.com.cn/developer/article/1598556?from=15425&frompage=seopage
3. https://cloud.tencent.com.cn/developer/article/1598557?from=15425&frompage=seopage
4. https://cloud.tencent.com.cn/developer/article/2479717?from=15425&frompage=seopage

### 设计方案总结：

- **腾讯云API**：通过腾讯云 DNSPod API 实现动态 DNS 更新（DDNS）。
- **Python编程**：使用 Python 编写脚本，简洁高效地处理 DDNS 更新任务。
- **Nuitka打包**：将 Python 脚本编译成高效的本地可执行文件，提升性能。
- **命令行传递参数**：通过命令行参数配置脚本，增强灵活性。
- `cron` **定时任务**：使用 Linux 的 `cron` 工具定时执行任务，优化功耗和资源占用。
- **错误处理与日志记录**：在程序中添加错误处理机制并记录日志，确保任务的可靠性与可追溯性。

### 关键优势：

- 高效、灵活、低功耗。
- 程序执行速度快，减少启动时间。
- 强化错误处理与日志记录，提升系统的稳定性与可维护性。