"""
cron: 5 8 * * *
new Env('游咔签到')
"""
import os
import sys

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
    tokens_env = os.getenv("HANXILU_TOKENS", "")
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

    info = res['user_info']
    lines = [
        f"用户ID: {res['uid']}",
        f"联系方式: {mask(info.get('email') or info.get('phone'))}",
        f"昵称: {info.get('nickname')}",
        f"等级: {info.get('grade')}",
        f"积分: {info.get('integral')}",
        f"经验: {info.get('exp')}",
        f"📅 当前连续签到天数：{res['continuous_days']} 天",
        f"📋 最近签到序列长度：{res['total_sign_days']} 天",
    ]
    if res['next_reward_days'] > 0:
        lines.append(f"🎯 距离下一个奖励还差 {res['next_reward_days']} 天 → {res['next_reward_info']}")
    else:
        lines.append(f"🏆 {res['next_reward_info']}")

    reward = res['sign_in_reward']
    if 'msg' in reward:
        lines.append(f"签到结果: {reward['msg']}")
    else:
        lines.append(f"签到奖励: 积分+{reward.get('integral', 0)}, 经验+{reward.get('exp', 0)}, 优惠券+{reward.get('coupons', 0)}")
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
        print("没有提供任何 token，请设置环境变量 HANXILU_TOKENS")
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
