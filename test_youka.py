"""游咔接口测试脚本

默认只读: 检查 token, 用户信息, 签到状态, 接口连通性, 不会触发签到.
加 --sign 才真实执行主站 + 社区签到.

用法:
    python3 test_youka.py
    python3 test_youka.py --sign
    python3 test_youka.py --token 你的token
"""
import argparse
import os
import sys
import time
from datetime import datetime, timedelta, timezone

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from YouKa import (
    get_community_checkin_status,
    get_community_profile,
    get_sign_in_date,
    get_sign_rules,
    get_user_detail,
    get_user_home,
    process_user,
)
from main import format_result

CN_TZ = timezone(timedelta(hours=8))


def mask(value):
    if not value:
        return "无"
    value = str(value)
    if "@" in value:
        name, domain = value.split("@", 1)
        return f"{name[:2]}***@{domain}"
    if len(value) >= 7:
        return f"{value[:3]}****{value[-4:]}"
    return "***"


def mask_token(token):
    if len(token) <= 10:
        return "***"
    return f"{token[:6]}***{token[-4:]}"


def load_tokens(cli_token):
    if cli_token:
        raw = cli_token
    else:
        raw = os.getenv("YOUKA_TOKENS", "")
    tokens = raw.replace("\n", ",").replace("&", ",").split(",")
    return [t.strip() for t in tokens if t.strip()]


def check_token(token):
    steps = []

    def run(name, func, fmt):
        start = time.perf_counter()
        try:
            value = func()
            cost = (time.perf_counter() - start) * 1000
            steps.append((name, True, fmt(value), cost))
            return value
        except Exception as e:
            cost = (time.perf_counter() - start) * 1000
            steps.append((name, False, str(e), cost))
            return None

    home = run(
        "主站用户信息",
        lambda: get_user_home(token),
        lambda d: f"uid={d.get('id')}, 昵称={d.get('nickname')}, VIP={'是' if d.get('isVip') else '否'}",
    )
    profile = run(
        "社区个人资料",
        lambda: get_community_profile(token),
        lambda d: (
            f"uid={d.get('uid')}, 邮箱={mask(d.get('email'))}, "
            f"社区等级={(d.get('community_level') or {}).get('name') or '未知'}"
        ),
    )

    uid = (home or {}).get("id") or (profile or {}).get("uid")
    if uid:
        run(
            "主站用户详情",
            lambda: get_user_detail(token, uid),
            lambda d: (
                f"邮箱={mask(d.get('email') or d.get('phone'))}, 等级={d.get('grade_name')}, "
                f"积分={d.get('integral')}, 经验={d.get('exp')}"
            ),
        )
        today = datetime.now(CN_TZ).strftime("%Y-%m-%d")

        def fmt_dates(dates):
            dates = dates or []
            latest = dates[0] if dates else "无"
            return f"今日={today}, 今日已签={'是' if today in dates else '否'}, 记录数={len(dates)}, 最近={latest}"

        run("主站签到日期", lambda: get_sign_in_date(token, uid), fmt_dates)
    else:
        steps.append(("主站用户详情", False, "跳过: 未取得 uid", 0))
        steps.append(("主站签到日期", False, "跳过: 未取得 uid", 0))

    run("签到规则", lambda: get_sign_rules(token), lambda rules: f"条数={len(rules)}")
    run(
        "社区签到状态",
        lambda: get_community_checkin_status(token),
        lambda d: (
            f"今日已签={'是' if d.get('checked_in') else '否'}, "
            f"连续={d.get('streak')} 天, 累计={d.get('total_days')} 天, "
            f"下次奖励={d.get('next_reward')}"
        ),
    )

    print("  接口检查:")
    for name, ok, detail, cost in steps:
        mark = "PASS" if ok else "FAIL"
        print(f"  [{mark}] {name}: {detail} ({cost:.0f}ms)")

    # 社区资料里的 uid 必须和主站 uid 一致
    if home and profile and home.get("id") != profile.get("uid"):
        print(f"  [FAIL] uid 不一致: 主站={home.get('id')}, 社区={profile.get('uid')}")
        steps.append(("uid 一致性", False, "不一致", 0))

    return all(ok for _, ok, _, _ in steps)


def main():
    parser = argparse.ArgumentParser(description="游咔接口测试脚本 (默认只读)")
    parser.add_argument("--sign", action="store_true", help="真实执行主站 + 社区签到")
    parser.add_argument("--token", help="直接指定 token, 默认读取环境变量 YOUKA_TOKENS")
    args = parser.parse_args()

    tokens = load_tokens(args.token)
    if not tokens:
        print("未找到 token, 请设置环境变量 YOUKA_TOKENS 或使用 --token")
        return 1

    print(f"模式: {'真实签到' if args.sign else '只读检查'}, 账号数: {len(tokens)}")
    failed = 0
    for idx, token in enumerate(tokens, 1):
        print(f"\n========== 用户 {idx} ({mask_token(token)}) ==========")
        if args.sign:
            try:
                res = process_user(token)
                print("\n".join(format_result(res)))
                ok = res["success"]
            except Exception as e:
                print(f"❌ 处理异常: {e}")
                ok = False
        else:
            ok = check_token(token)
        if not ok:
            failed += 1

    print(f"\n测试完成: 成功 {len(tokens) - failed}, 失败 {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
