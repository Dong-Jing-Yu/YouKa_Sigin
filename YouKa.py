# hansilu.py
import requests
import re
from datetime import datetime, timedelta, timezone

BASE_URL = "https://xin01.hansilu.fun"
CN_TZ = timezone(timedelta(hours=8))  # 固定北京时间，不依赖容器时区

FORM = "application/x-www-form-urlencoded"
JSON = "application/json; charset=UTF-8"

def build_headers(token, content_type=None):
    """所有接口共用的请求头，改版本号只需改这里"""
    headers = {
        "token": token,
        "version": "5.0.7",
        "version-code": "107",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/4.11.0",
    }
    if content_type:
        headers["content-type"] = content_type
    return headers

# ---------- 基础 API 函数 ----------
def get_user_id(token):
    url = f"{BASE_URL}/v2/api/user/home"
    headers = build_headers(token)
    resp = requests.post(url, headers=headers, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"获取用户ID失败: {data}")
    return data["data"]["id"]

def get_user_detail(token, uid):
    url = f"{BASE_URL}/Api/User/getUserHome"
    headers = build_headers(token, FORM)
    data = {"uid": uid, "fuid": uid}
    resp = requests.post(url, headers=headers, data=data, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取用户详情失败: {result}")
    return result["data"]

def get_look_record(token, uid, app_type=0, page_size=10, page=1, type=0):
    url = f"{BASE_URL}/Api/Home/getLookRecord"
    headers = build_headers(token, FORM)
    data = {
        "uid": uid,
        "app_type": app_type,
        "pageSize": page_size,
        "page": page,
        "type": type,
    }
    resp = requests.post(url, headers=headers, data=data, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取浏览记录失败: {result}")
    return result

def get_user_settings(token):
    url = f"{BASE_URL}/v2/api/user/settings"
    headers = build_headers(token)
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"获取用户设置失败: {data}")
    return data["data"]

def set_user_settings(token, auth_token, chat_token, website_token):
    url = f"{BASE_URL}/v2/api/user/settingsset"
    headers = build_headers(token, JSON)
    payload = {
        "authToken": auth_token,
        "chatToken": chat_token,
        "websiteToken": website_token,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("code") != 0:
        raise Exception(f"更新用户设置失败: {result}")
    return result

def get_sign_in_date(token, uid):
    url = f"{BASE_URL}/Api/Home/getSignInDate"
    headers = build_headers(token, FORM)
    data = {"uid": uid}
    resp = requests.post(url, headers=headers, data=data, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取签到日期失败: {result}")
    return result.get("data", [])

def sign_in(token, uid):
    url = f"{BASE_URL}/Api/Home/signIn"
    headers = build_headers(token, FORM)
    data = {"uid": uid}
    resp = requests.post(url, headers=headers, data=data, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"签到失败: {result}")
    return result.get("data", {})

def get_sign_rules(token, type=10):
    url = f"{BASE_URL}/Api/Public/pageContent"
    headers = build_headers(token, FORM)
    data = {"type": type}
    resp = requests.post(url, headers=headers, data=data, timeout=10)
    resp.raise_for_status()
    result = resp.json()
    if result.get("state", {}).get("code") != 0:
        raise Exception(f"获取页面内容失败: {result}")
    html_content = result.get("data", {}).get("content", "")
    text = re.sub(r'<[^>]+>', ' ', html_content)
    rules = []
    pattern = re.compile(r'连续签到\s*(\d+)\s*天奖励\s*(\d+)\s*([^\d\s，。；、,.;]+)')
    for match in pattern.finditer(text):
        rules.append({"days": int(match.group(1)), "reward": f"{match.group(2)}{match.group(3)}"})
    return rules

# ---------- 组合处理 ----------
def process_user(token):
    result = {
        "token": token,
        "success": False,
        "uid": None,
        "user_info": {},
        "settings": {},
        "sign_in_today": False,
        "sign_in_reward": {},
        "sign_rules": [],
        "total_sign_days": 0,
        "continuous_days": 0,
        "next_reward_days": 0,
        "next_reward_info": "",
        "error": None
    }
    try:
        uid = get_user_id(token)
        result["uid"] = uid

        # 先签到：后面的查询失败不会影响签到
        signed_set = set(get_sign_in_date(token, uid) or [])
        now = datetime.now(CN_TZ)
        today = now.strftime("%Y-%m-%d")

        if today in signed_set:
            result["sign_in_reward"] = {"msg": "今日已签到"}
        else:
            result["sign_in_reward"] = sign_in(token, uid) or {"msg": "签到成功（接口未返回奖励信息）"}
            signed_set.add(today)
        result["sign_in_today"] = True
        result["total_sign_days"] = len(signed_set)

        # 签到之后再统计连续天数，才能包含今天
        continuous = 0
        check_date = now
        while check_date.strftime("%Y-%m-%d") in signed_set:
            continuous += 1
            check_date -= timedelta(days=1)
        result["continuous_days"] = continuous

        # 以下是附加信息，失败只提示，不算签到失败
        try:
            user_info = get_user_detail(token, uid).get("user", {})
            result["user_info"] = {
                "nickname": user_info.get("name"),
                "email": user_info.get("email"),
                "phone": user_info.get("phone"),
                "grade": user_info.get("grade_name"),
                "integral": user_info.get("integral"),
                "exp": user_info.get("exp"),
            }
        except Exception as e:
            print(f"⚠️ 用户信息获取失败: {e}")

        try:
            rules = sorted(get_sign_rules(token), key=lambda x: x["days"])
            result["sign_rules"] = rules
            next_reward = next((r for r in rules if r["days"] > continuous), None)
            matched = next((r for r in rules if r["days"] == continuous), None)
            if next_reward:
                result["next_reward_days"] = next_reward["days"] - continuous
                result["next_reward_info"] = f"奖励 {next_reward['reward']}"
            elif matched:
                result["next_reward_info"] = f"已获得连续签到 {continuous} 天奖励（{matched['reward']}）"
            elif rules:
                result["next_reward_info"] = "已达成所有签到奖励"
            else:
                result["next_reward_info"] = "未读取到签到规则"
        except Exception as e:
            result["next_reward_info"] = "签到规则获取失败"
            print(f"⚠️ 签到规则获取失败: {e}")

        result["success"] = True
    except Exception as e:
        result["error"] = str(e)
    return result