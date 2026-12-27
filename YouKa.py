# YouKa.py
import os
import re
import time
from datetime import datetime, timedelta, timezone

import requests

JK_BASE_URL = "http://jk.jsxmzl.com"
SPP_BASE_URL = "https://spp.szxmzjshjz.com/api/mobile/index.php"

APP_VERSION = "6.0.0"
APP_VERSION_CODE = "600"
DEFAULT_DEVICE_UUID = "cb1417bd91c2e1ce"
CN_TZ = timezone(timedelta(hours=8))


def build_headers(token, content_type=None, bearer=False):
    """App 6.0.0 公共请求头, 主站用 token 头, 社区用 Bearer"""
    headers = {
        "user-agent": "OkHttp",
        "version": APP_VERSION,
        "version-code": APP_VERSION_CODE,
        "iversison": "100",
        "device-uuid": os.getenv("YOUKA_DEVICE_UUID", DEFAULT_DEVICE_UUID),
    }
    if bearer:
        headers["accept"] = "application/json"
        headers["authorization"] = f"Bearer {token}"
    else:
        headers["token"] = token
    if content_type:
        headers["content-type"] = content_type
    return headers


def _request(method, url, retries=3, timeout=15, **kwargs):
    """网络抖动时自动重试, 比如 connection reset / refused / 超时"""
    last_error = None
    for attempt in range(retries):
        try:
            return requests.request(method, url, timeout=timeout, **kwargs)
        except (requests.ConnectionError, requests.Timeout) as e:
            last_error = e
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
    raise last_error


def _json(resp):
    resp.raise_for_status()
    try:
        return resp.json()
    except ValueError:
        raise Exception(f"接口返回非 JSON: HTTP {resp.status_code} {resp.text[:200]}")


# ---------- 用户信息 ----------

def get_user_home(token):
    """POST /v2/api/user/home, 只凭 token 返回 id, 昵称, VIP 等"""
    url = f"{JK_BASE_URL}/v2/api/user/home"
    result = _json(_request("POST", url, headers=build_headers(token)))
    if result.get("code") != 0:
        raise Exception(f"获取用户信息失败: {result.get('msg') or result}")
    return result.get("data") or {}


def get_user_detail(token, uid):
    """POST /Api/User/getUserHome, 用 uid 查邮箱, 等级, 积分, 经验等"""
    url = f"{JK_BASE_URL}/Api/User/getUserHome"
    data = {"uid": uid, "fuid": uid}
    result = _json(_request("POST", url, headers=build_headers(token), data=data))
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取用户详情失败: {result.get('state')}")
    return (result.get("data") or {}).get("user") or {}


def get_community_profile(token):
    """GET /my/profile, 只凭 Bearer token 返回 uid, 邮箱, 社区等级等"""
    url = f"{SPP_BASE_URL}/my/profile"
    result = _json(_request("GET", url, headers=build_headers(token, bearer=True)))
    if result.get("code") != 200:
        raise Exception(f"获取社区资料失败: {result.get('message') or result}")
    return result.get("data") or {}


# ---------- 主站签到 ----------

def get_sign_in_date(token, uid):
    url = f"{JK_BASE_URL}/Api/Home/getSignInDate"
    result = _json(_request("POST", url, headers=build_headers(token), data={"uid": uid}))
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取签到日期失败: {result.get('state')}")
    return result.get("data") or []


def sign_in(token, uid):
    url = f"{JK_BASE_URL}/Api/Home/signIn"
    result = _json(_request("POST", url, headers=build_headers(token), data={"uid": uid}))
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"签到失败: {result.get('state')}")
    return result.get("data") or {}


def get_sign_rules(token, type=10):
    url = f"{JK_BASE_URL}/Api/Public/pageContent"
    result = _json(_request("POST", url, headers=build_headers(token), data={"type": type}))
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取签到规则失败: {result.get('state')}")
    html_content = (result.get("data") or {}).get("content", "")
    text = re.sub(r"<[^>]+>", " ", html_content)
    rules = []
    pattern = re.compile(r"连续签到\s*(\d+)\s*天奖励\s*(\d+)\s*([^\d\s，。；、,.;]+)")
    for match in pattern.finditer(text):
        rules.append({"days": int(match.group(1)), "reward": f"{match.group(2)}{match.group(3)}"})
    return rules


def do_main_sign_in(token, uid):
    signed = set(get_sign_in_date(token, uid) or [])
    now = datetime.now(CN_TZ)
    today = now.strftime("%Y-%m-%d")

    if today in signed:
        reward = {"msg": "今日已签到"}
    else:
        reward = sign_in(token, uid) or {}
        signed.add(today)

    continuous = 0
    check_date = now
    while check_date.strftime("%Y-%m-%d") in signed:
        continuous += 1
        check_date -= timedelta(days=1)

    return {
        "sign_in_today": True,
        "sign_in_reward": reward,
        "total_sign_days": len(signed),
        "continuous_days": continuous,
    }


# ---------- 社区签到 ----------

def get_community_checkin_status(token):
    url = f"{SPP_BASE_URL}/checkin/status"
    result = _json(_request("GET", url, headers=build_headers(token, bearer=True)))
    if result.get("code") != 200:
        raise Exception(f"获取社区签到状态失败: {result.get('message') or result}")
    return result.get("data") or {}


def do_community_checkin(token):
    status = get_community_checkin_status(token)

    if status.get("checked_in"):
        today = status.get("today") or {}
        return {
            "ok": True,
            "already": True,
            "msg": "今日已签到",
            "reward": today.get("reward", 0),
            "streak": status.get("streak", 0),
            "total_days": status.get("total_days", 0),
            "next_reward": status.get("next_reward", 0),
        }

    do_url = f"{SPP_BASE_URL}/checkin/do"
    result = _json(
        _request(
            "POST",
            do_url,
            headers=build_headers(token, content_type="application/json", bearer=True),
            json={},
        )
    )
    if result.get("code") != 200:
        raise Exception(f"社区签到失败: {result.get('message') or result}")
    data = result.get("data") or {}
    status = data.get("status") or {}
    duplicate = bool(data.get("duplicate"))
    return {
        "ok": True,
        "already": duplicate,
        "msg": "今日已签到" if duplicate else "签到成功",
        "reward": data.get("reward", 0),
        "experience": data.get("awarded_experience", 0),
        "streak": status.get("streak", 0),
        "total_days": status.get("total_days", 0),
        "next_reward": status.get("next_reward", 0),
    }


# ---------- 组合处理 ----------

def process_user(token):
    result = {
        "token": token,
        "success": False,
        "uid": None,
        "user_info": {},
        "sign_in_today": False,
        "sign_in_reward": {},
        "sign_rules": [],
        "total_sign_days": 0,
        "continuous_days": 0,
        "next_reward_days": 0,
        "next_reward_info": "",
        "matched_reward_info": "",
        "community": {},
        "error": None,
    }
    try:
        home = get_user_home(token)
        profile = {}
        try:
            profile = get_community_profile(token)
        except Exception as e:
            print(f"⚠️ 社区资料获取失败: {e}")

        uid = home.get("id") or profile.get("uid")
        if not uid:
            raise Exception("无法获取用户ID")
        result["uid"] = uid

        # 先签主站, 后续查询失败不影响签到
        result.update(do_main_sign_in(token, uid))

        # 用户详情放在签到之后, 经验值才是更新后的
        try:
            detail = get_user_detail(token, uid)
        except Exception as e:
            print(f"⚠️ 用户详情获取失败: {e}")
            detail = {}

        community_level = (profile.get("community_level") or {}).get("name") or profile.get("community_level")
        result["user_info"] = {
            "nickname": detail.get("name") or home.get("nickname") or profile.get("username"),
            "email": detail.get("email") or profile.get("email"),
            "phone": detail.get("phone") or profile.get("phone"),
            "grade": detail.get("grade_name"),
            "integral": detail.get("integral", profile.get("integral")),
            "exp": detail.get("exp"),
            "community_level": community_level,
        }

        # 签到规则和下一个奖励
        try:
            rules = sorted(get_sign_rules(token), key=lambda x: x["days"])
            result["sign_rules"] = rules
            continuous = result["continuous_days"]
            matched = next((r for r in rules if r["days"] == continuous), None)
            next_reward = next((r for r in rules if r["days"] > continuous), None)
            if matched:
                result["matched_reward_info"] = f"已获得连续签到 {continuous} 天奖励 ({matched['reward']})"
            if next_reward:
                result["next_reward_days"] = next_reward["days"] - continuous
                result["next_reward_info"] = f"奖励 {next_reward['reward']}"
            elif matched:
                result["next_reward_info"] = result["matched_reward_info"]
            elif rules:
                result["next_reward_info"] = "已达成所有签到奖励"
            else:
                result["next_reward_info"] = "未读取到签到规则"
        except Exception as e:
            result["next_reward_info"] = "签到规则获取失败"
            print(f"⚠️ 签到规则获取失败: {e}")

        # 社区签到失败不影响主站签到结果
        try:
            result["community"] = do_community_checkin(token)
        except Exception as e:
            result["community"] = {"ok": False, "error": str(e)}

        result["success"] = True
    except Exception as e:
        result["error"] = str(e)
    return result
