import argparse
import logging
import sys
import requests

"""
最小可用 DDNS（方案A，已知 record_id）：
- 获取公网 IP；
- 直接调用 DNSPod Record.Modify 更新解析记录；
- 仅保留必要函数与日志，结构简洁清晰。
"""


DNSPOD_API = "https://dnsapi.cn"
USER_AGENT = "DDNS-Python/OptionA (https://github.com/)"


def setup_logger() -> logging.Logger:
    """创建并返回一个简单的控制台日志记录器。"""
    logger = logging.getLogger("ddns")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def get_public_ip(logger: logging.Logger) -> str:
    """查询并返回当前公网 IP。

    默认从 ipify 获取，失败则抛出异常。
    """
    url = "https://api.ipify.org"
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        ip = resp.text.strip()
        logger.info(f"Public IP: {ip}")
        return ip
    except Exception as e:
        logger.error(f"Fetch public IP failed: {e}")
        raise


def _post(api: str, data: dict) -> dict:
    """表单 POST 到 DNSPod 接口并返回 JSON。"""
    headers = {"User-Agent": USER_AGENT}
    resp = requests.post(api, data=data, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()


def dnspod_record_modify(login_token: str, domain: str, record_id: str, sub_domain: str, record_type: str, value: str, ttl: int, logger: logging.Logger) -> None:
    """修改一条已存在的解析记录。"""
    api = f"{DNSPOD_API}/Record.Modify"
    data = {
        "login_token": login_token,
        "format": "json",
        "lang": "cn",
        "domain": domain,
        "record_id": record_id,
        "sub_domain": sub_domain,
        "record_type": record_type,
        "record_line": "默认",
        "value": value,
        "ttl": str(ttl),
    }
    result = _post(api, data)
    code = result.get("status", {}).get("code")
    if code != "1":
        msg = result.get("status", {}).get("message", "")
        logger.error(f"Record.Modify error: code={code} msg={msg}")
        raise RuntimeError(f"Record.Modify failed: {msg}")


def parse_args():
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="DNSPod DDNS updater (Option A)")
    parser.add_argument("--token-id", required=True, help="DNSPod login token ID")
    parser.add_argument("--token-key", required=True, help="DNSPod login token Key")
    parser.add_argument("--domain", required=True, help="Root domain, e.g., example.com")
    parser.add_argument("--subdomain", required=True, help="Subdomain, e.g., home")
    parser.add_argument("--record-id", required=True, help="DNSPod record id for the subdomain")
    parser.add_argument("--record-type", default="A", help="Record type, A/AAAA")
    parser.add_argument("--ttl", type=int, default=600, help="Record TTL seconds")
    # 支持多条记录：可重复传入 --record，格式：subdomain,record_id[,record_type[,ttl]]
    # 示例：--record @,11111111 --record www,22222222,AAAA,600
    parser.add_argument(
        "--record",
        action="append",
        help="记录项：subdomain,record_id[,record_type[,ttl]]；可重复",
    )
    return parser.parse_args()


def main() -> int:
    """程序入口：获取公网 IP 并更新 DNS 记录。

    简化版：当已知 record_id 且可在控制台查看时，直接调用 Record.Modify。
    """
    logger = setup_logger()
    try:
        args = parse_args()
        # 登录 Token 按 DNSPod 规范拼接为 "ID,Token"
        login_token = f"{args.token_id},{args.token_key}"
        ip_value = get_public_ip(logger)
        # 若提供 --record（可重复），则批量更新；否则按单条参数更新
        if args.record:
            for entry in args.record:
                # 解析项：subdomain,record_id[,record_type[,ttl]]
                parts = [p.strip() for p in entry.split(",") if p.strip()]
                if len(parts) < 2:
                    raise ValueError(f"Invalid --record entry: {entry}")
                subdomain = parts[0]
                record_id = parts[1]
                record_type = parts[2] if len(parts) >= 3 and parts[2] else args.record_type
                ttl = int(parts[3]) if len(parts) >= 4 and parts[3] else args.ttl

                dnspod_record_modify(
                    login_token=login_token,
                    domain=args.domain,
                    record_id=str(record_id),
                    sub_domain=subdomain,
                    record_type=record_type,
                    value=ip_value,
                    ttl=ttl,
                    logger=logger,
                )
                logger.info(
                    f"Updated {subdomain} (record_id={record_id}) via Record.Modify"
                )
        else:
            # 已知 record_id 的极简方案：直接修改记录值（单条）
            dnspod_record_modify(
                login_token=login_token,
                domain=args.domain,
                record_id=str(args.record_id),
                sub_domain=args.subdomain,
                record_type=args.record_type,
                value=ip_value,
                ttl=args.ttl,
                logger=logger,
            )
            logger.info("DDNS updated via Record.Modify")
        return 0
    except SystemExit:
        # argparse may raise SystemExit for --help; let it propagate
        raise
    except Exception as e:
        logger.error(f"DDNS failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())


