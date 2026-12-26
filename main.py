"""
cron: 5 8 * * *
new Env('游咔签到')
"""
import os
import sys

# Windows 本地运行时默认 GBK 编码, 遇到 emoji 会报 UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from YouKa import process_user


def mask(value):
    """邮箱、手机号打码后再写入日志"""
    if not value:
        return "无"
    value = str(value)
    if "@" in value:
        name, domain = value.split("@", 1)
        return f"{name[:2]}***@{domain}"
    if len(value) >= 7:
        return f"{value[:3]}****{value[-4:]}"
    return "***"


def load_tokens():
    tokens_env = os.getenv("YOUKA_TOKENS", "")
    if tokens_env:
        # 支持换行、逗号、&（青龙同名变量的连接符）
        tokens = tokens_env.replace('\n', ',').replace('&', ',').split(',')
    else:
        # 测试用硬编码，请替换
        tokens = [
            "xxxxxx",
        ]
    return [t.strip() for t in tokens if t.strip() and t.strip() != "xxxxxx"]


def format_result(res):
    if not res["success"]:
        return [f"❌ 处理失败: {res['error']}"]

    info = res.get('user_info') or {}
    lines = [
        f"用户ID: {res['uid']}",
        f"昵称: {info.get('nickname') or '未知'}",
        f"联系方式: {mask(info.get('email') or info.get('phone'))}",
    ]
    if info.get('grade'):
        lines.append(f"等级: {info['grade']}")
    if info.get('integral') is not None:
        lines.append(f"积分: {info['integral']}")
    if info.get('exp') is not None:
        lines.append(f"经验: {info['exp']}")

    reward = res.get('sign_in_reward') or {}
    if 'msg' in reward:
        lines.append(f"主站签到: {reward['msg']}")
    else:
        lines.append(
            f"主站签到: 成功 (积分+{reward.get('integral', 0)}, "
            f"经验+{reward.get('exp', 0)}, 优惠券+{reward.get('coupons', 0)})"
        )

    lines.append(f"📅 主站连续签到：{res['continuous_days']} 天")
    if res.get('matched_reward_info'):
        lines.append(f"🏅 {res['matched_reward_info']}")
    if res['next_reward_days'] > 0:
        lines.append(f"🎯 距离下一个奖励还差 {res['next_reward_days']} 天 -> {res['next_reward_info']}")
    elif res.get('next_reward_info'):
        lines.append(f"🏆 {res['next_reward_info']}")

    community = res.get('community') or {}
    if community.get('ok'):
        if community.get('already'):
            lines.append(
                f"社区签到: 今日已签到 (连续 {community.get('streak', 0)} 天, "
                f"累计 {community.get('total_days', 0)} 天)"
            )
        else:
            lines.append(
                f"社区签到: 成功, 奖励+{community.get('reward', 0)}, "
                f"成长+{community.get('experience', 0)} (连续 {community.get('streak', 0)} 天, "
                f"累计 {community.get('total_days', 0)} 天)"
            )
    else:
        lines.append(f"社区签到: 失败 ({community.get('error') or '未知错误'})")

    if info.get('community_level'):
        lines.append(f"社区等级: {info['community_level']}")
    return lines


def notify(title, content):
    """青龙环境下推送通知，本地运行时没有 notify.py 则跳过"""
    try:
        from notify import send
    except ImportError:
        return
    try:
        send(title, content)
    except Exception as e:
        print(f"⚠️ 通知发送失败: {e}")


def main():
    tokens = load_tokens()
    if not tokens:
        print("没有提供任何 token，请设置环境变量 YOUKA_TOKENS")
        return 1

    reports = []
    failed = 0
    for idx, token in enumerate(tokens, 1):
        header = f"========== 处理第 {idx} 个用户 =========="
        print(f"\n{header}")
        try:
            res = process_user(token)
            lines = format_result(res)
            ok = res["success"]
        except Exception as e:  # 单个账号异常不影响其他账号
            lines = [f"❌ 处理异常: {e}"]
            ok = False
        if not ok:
            failed += 1
        text = "\n".join(lines)
        print(text)
        reports.append(f"{header}\n{text}")

    title = f"游咔签到：成功 {len(tokens) - failed}，失败 {failed}"
    notify(title, "\n\n".join(reports))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
