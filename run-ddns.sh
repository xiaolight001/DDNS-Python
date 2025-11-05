#!/usr/bin/env bash

# 启动脚本（最小可用）。按需替换下方变量，然后执行本脚本。
# 依赖：
# - Python 3
# - requests 库（安装：pip install -r requirements.txt）
# 可选：使用虚拟环境：source .venv/bin/activate

# TOKEN_ID/TOKEN_KEY（必填）：
# 登录 DNSPod 控制台 -> 用户中心 -> 安全设置 -> API Token 获取。
# TOKEN_ID：API Token 的 ID
# TOKEN_KEY：API Token 的 Key
TOKEN_ID="你的ID"
TOKEN_KEY="你的TOKEN"

# DOMAIN（必填）：根域名（不带子域）。
# 本示例：同时更新 xiaolight.cn（@）与 www.xiaolight.cn（www）。
DOMAIN="xiaolight.cn"

# RECORD_ID（必填）：各记录的“记录ID”（在控制台的记录详情可见）。
# - 根域（@）记录ID：
RECORD_ID_ROOT="11111111"
# - www 记录ID：
RECORD_ID_WWW="22222222"

# RECORD_TYPE：A=IPv4，AAAA=IPv6。根据你的公网出口类型选择。
RECORD_TYPE="A"

# TTL：解析记录的生存时间（秒），如 600（10 分钟）。
TTL=600

# 运行：一次执行内同时更新两条记录（@ 与 www）。
python main.py --token-id "$TOKEN_ID" --token-key "$TOKEN_KEY" \
  --domain "$DOMAIN" --record-type "$RECORD_TYPE" --ttl "$TTL" \
  --record @,"$RECORD_ID_ROOT" \
  --record www,"$RECORD_ID_WWW"

# 提示：
# - 首次需赋予执行权限：chmod +x run-ddns.sh
# - 定时执行（Linux cron）：*/5 * * * * /bin/bash /path/to/run-ddns.sh >> /var/log/ddns.log 2>&1
# - 若记录未更新：确认 RECORD_ID 是否与 SUBDOMAIN/RECORD_TYPE 匹配；确认 Token 有写权限；
#   并检查网络是否能访问 https://api.ipify.org 与 https://dnsapi.cn


