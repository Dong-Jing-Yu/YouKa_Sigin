# 游咔 (YouKa) 接口汇总

数据来源(2026-12-26): 抓包 (App 版本 `6.0.0 (600)`, 包名 `com.youka.cc`)

> 说明: 文档中的 `<TOKEN>`、`<UID>`、`<EMAIL>`、`<CODE>` 已脱敏

## 目录

- [通用说明](#通用说明)
- [一、配置与授权](#一配置与授权)
- [二、主站 / 游戏接口 (jk.jsxmzl.com)](#二主站--游戏接口-jkjsxmzlcom)
- [三、漫画 / 视频 / 账号接口 (wss.0571xfj.com)](#三漫画--视频--账号接口-wss0571xfjcom)
- [四、社区 / 签到接口 (spp.szxmzjshjz.com)](#四社区--签到接口-sppszxmzjshjzcom)
- [五、接口速查表](#五接口速查表)

---

## 通用说明

### 域名分工

| 域名 | 协议 | 用途 | 抓包文件 |
| --- | --- | --- | --- |
| `api.hlby888.com` | HTTPS | 全局配置 / 密钥下发 (`gen.php`) | `api.hlby888.com.har` |
| `jk.jsxmzl.com` | HTTP | 主站, 游戏列表 / 用户 / 签到 / 公告 | `jk.jsxmzl.com.har` |
| `wss.0571xfj.com` | HTTPS | 漫画 / 卡通视频 / 账号登录 | `wss.0571xfj.com.har` |
| `spp.szxmzjshjz.com` | HTTPS | 社区, 签到, 帖子, 个人资料 | `spp.szxmzjshjz.com.har` |
| `www.62v.net` | HTTPS | 设备授权校验 (`auth/index.php`) | `www.62v.net.har` |

图片 / 资源域名 (响应里出现, 不是接口):
- 游戏图片: `tp.hnzwxt.net`
- 漫画 / 视频封面: `bilibili-img.djjaj.com`
- 视频: `youku-video.antpolymer.com`
- 头像 / 论坛图标: `23.249.28.99`

### 公共请求头

`jk.jsxmzl.com` 与 `wss.0571xfj.com` 共用:

| Header | 值 | 说明 |
| --- | --- | --- |
| `user-agent` | `OkHttp` | 固定 |
| `version` | `6.0.0` | App 版本名 |
| `version-code` | `600` | App 版本号 |
| `iversison` | `100` | 抓包里就是这个拼写 (少个 e), 固定值 |
| `device-uuid` | `<DEVICE_UUID>` | 设备标识, 抓包值 `cb1417bd91c2e1ce` |
| `token` | `<TOKEN>` | 登录后返回, 部分公开接口不携带 |

`spp.szxmzjshjz.com` 额外使用:

| Header | 值 |
| --- | --- |
| `accept` | `application/json` |
| `authorization` | `Bearer <TOKEN>` (与主站 token 同一个值) |

`www.62v.net` 使用浏览器式 UA: `Dalvik/2.1.0 (Linux; U; Android 15; 22081212C Build/AQ3A.240912.001)`.

### 请求体格式

- **multipart/form-data**: 主站 `/Api/*` 和 `wss` 的大部分 POST, Dio 生成的 boundary 形如 `--dio-boundary-<数字>`, 字段按普通表单字段取即可.
- **无请求体**: 主站 `/v2/api/*` 和 `wss` 的部分 POST 只靠 token 和 header, 抓包里没有 `content-type` 也没有 body.
- **application/json**: 社区 `checkin/do`、`checkin/history/sync`, 请求体为 `{}`.
- **application/x-www-form-urlencoded**: 仅 `www.62v.net/auth/index.php`.

### 响应包装格式

| 来源 | 成功判定 | 外层结构 |
| --- | --- | --- |
| 主站 `/Api/*` | `state.code == 0` | `{ data, state: {code, msg, debugMsg, url}, pageInfo? }` |
| 主站 `/v2/api/*` | `code == 0` | `{ code, data }` |
| `wss` `/api/*` | `status == "success"` | `{ status, timestamp, data }` |
| 社区 | `code == 200` | `{ code, message, data, request_id }` |
| `www.62v.net` | `status == 1` | `{ status, agentPwd, msg, DataSummary }` |

---

## 一、配置与授权

### 1. GET `https://api.hlby888.com/gen.php`

全局配置 / 密钥接口, 无参数, 只要 `user-agent: OkHttp`.

响应 JSON 字段 (值多为十六进制加密串):

| 字段 | 示例 / 说明 |
| --- | --- |
| `user_api` / `user_api1` / `user_api2` | 用户相关 API 密钥 |
| `ct_api` / `ct_api2` | 卡通 (cartoon) 相关密钥 |
| `share_api` / `yk_video_share_api` / `yk_cartoon_share_api` | 分享相关密钥 |
| `yk_social_comment_task_img1` / `yk_social_comment_task_img2` | 社区评论任务图片密钥 |
| `yk_image_host_ori` / `yk_image_host_new` | 图片主机配置 |
| `cartoon_support_url` | 卡通支持链接配置 |
| `sq_api1` / `sq_api2` | 社区 API 密钥 |
| `API1` | 空字符串 |
| `user_gg` | `https://mail.qq.com/` |
| `download` | `https://baidu.com` |
| `tu` | `https://tp.hnzwxt.net/uploads/chuanshu/...png` |
| `bb` | `open1` |
| `newcontent` | `系统维护,稍后开放` |

---

### 2. POST `https://www.62v.net/auth/index.php`

设备 / 安装来源校验, 无 token.

请求体 (`application/x-www-form-urlencoded`):

| 字段 | 抓包示例 |
| --- | --- |
| `devices` | `Redmi%2Fditing%2Fditing%3A15%2FAQ3A.240912.001%2FOS2.0.215.0.VOACNXM%3Auser%2Frelease-keys` |
| `algorithm` | `11` |
| `code_num` | 64 位 hex 串 |
| `uuid` | `QXI5xAIGs3wKxoF7QJ7H` |
| `package_name` | `com.youka.cc` |
| `label` | `游咔` (URL 编码) |
| `data_sum` | `2989558364` |
| `ze_data_sum` | `1901868517` |
| `ze_geth_sum` | `3278716857` |
| `build_type` | 32 位 hex 串 |
| `sigaction_legion` | 32 位 hex 串 |
| `build_type_sum` | `2249975524` |
| `build_type_sum_mixed` | `4148679425` |

响应:

```json
{
  "status": 1,
  "agentPwd": "f7948206b5fc759b6f8cfc7b2602c95d500458bc1a68cc44556374ded4c1187e",
  "msg": "Rest of 994731hr(s)",
  "DataSummary": ""
}
```

> 这些字段是设备指纹和签名计算结果, 脚本化复现的意义不大.

---

## 二、主站 / 游戏接口 (jk.jsxmzl.com)

Base URL: `http://jk.jsxmzl.com`

### 摘要

| # | 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- | --- |
| 1 | GET | `/v2/api/game/batch` | 带 token | 批量获取游戏信息 |
| 2 | POST | `/Api/User/getUserHome` | 带 token | 用户主页 (旧版) |
| 3 | POST | `/Api/Novel/getUserIntegral` | 带 token | 用户积分 / 贡献 |
| 4 | POST | `/v2/api/recommend/getTaggingAppList` | 带 token | 标签推荐游戏列表 |
| 5 | POST | `/Api/Home/getEssenceComment` | 可选 | 精华评论列表 |
| 6 | GET | `/v2/api/banner/getBanner` | 可选 | Banner / 广告位 |
| 7 | POST | `/Api/Home/getLookRecord` | 带 token | 浏览记录 |
| 8 | POST | `/v2/api/user/home` | 带 token | 用户主页 (v2) |
| 9 | POST | `/Api/Home/getSignInDate` | 带 token | 已签到日期列表 |
| 10 | POST | `/Api/Public/pageContent` | 带 token | 页面内容 (签到规则) |
| 11 | GET | `/v2/api/user/settings` | 带 token | 第三方聊天 / 推送 token |
| 12 | POST | `/v2/api/user/getUserNewNoticeCount` | 带 token | 未读通知数量 |
| 13 | POST | `/Api/Home/getLeaderboard` | 未带 token | 排行榜 |
| 14 | POST | `/Api/Home/getAppLabel` | 未带 token | 游戏标签列表 |
| 15 | POST | `/Api/Home/getBigPicApp` | 未带 token | 大图推荐游戏 |
| 16 | POST | `/Api/Home/showSwitch` | 未带 token | 全局开关 / 公告配置 |

### 1. GET `/v2/api/game/batch`

Query: `ids=32569` (多个 id 以逗号分隔, 抓包只验证了单个 id)

响应 `code=0`, `data`:

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `items[]` | array | 游戏对象列表 |
| `items[].id` | int | 游戏 id |
| `items[].uid` | int | 上传者 uid |
| `items[].name` | string | 游戏名 |
| `items[].icon` / `pic` / `pics[]` | string / array | 图标和截图 |
| `items[].version` / `size` / `score` | string | 版本 / 大小 / 评分 |
| `items[].down_url` / `package` / `is_speed_down` | - | 下载地址 / 包名 / 是否加速下载 |
| `items[].fee_status` / `down_integral` / `is_gratis_down` | - | 收费状态 / 所需积分 / 是否免费下载 |
| `items[].labels[]` | array | 标签 |
| `data.total` | int | 总数 |

### 2. POST `/Api/User/getUserHome`

请求 (`multipart/form-data`):

| 字段 | 示例 | 说明 |
| --- | --- | --- |
| `uid` | `<UID>` | 目标用户 uid |
| `fuid` | `<UID>` | 当前登录用户 uid (与 uid 相同) |

响应 `data`:
- `attention` / `collect` / `fans` / `posts`
- `user`: `uid`, `email`, `name`, `sex`, `integral`, `exp`, `contribution`, `grade_id`, `grade_name`, `share_code`, `member_end`, `is_sign`, `day_appdown{usecount, day_appdown_count, share_count, sum_count}`, `share_url`, `invite_coupon_amount`, `is_attention`
- `gallerys[]`, `apps[]`, `sheets[]`, `dress{}`
- `state.code == 0`

### 3. POST `/Api/Novel/getUserIntegral`

请求 (`multipart/form-data`): `uid=<UID>`

响应: `data: { integral: "6", contribution: "0" }`, `state.code == 0`

### 4. POST `/v2/api/recommend/getTaggingAppList`

请求: 无 body, 只带通用 header + token.

响应 `code=0`, `data` 为游戏数组:

`id`, `name`, `icon`, `cover`, `introduction`, `downCount`, `video`, `score`, `size`, `feeStatus`, `createdAt`, `updatedAt`, `labels[{id, name}]`, `hot_tags[]`, `original_tags[]`

### 5. POST `/Api/Home/getEssenceComment`

请求 (`multipart/form-data`):

| 字段 | 示例 |
| --- | --- |
| `page` | `1` |
| `pageSize` | `10` 或 `7` |

响应 `data[]` 每条评论:

`id`, `uid`, `app_id`, `score`, `zan_count`, `reply_count`, `phone_type`, `content`, `createtime`, `createtime_f`, `pics[]`, `is_essence`, `is_me`, `reply_id`, `tail_id`, `user{...}`, `app{id, icon, pic, pics, name, size, score, down_url, ...}`, `tail{}`, `replys[]`

外层还有 `state` 和 `pageInfo{total, count, pageCount, page, hasMore}`.

### 6. GET `/v2/api/banner/getBanner`

Query: `name=<位置名>`

抓包出现过的 `name`:

| 域名 | name | 说明 | 结果 |
| --- | --- | --- | --- |
| `jk.jsxmzl.com` | `game_home` | 游戏首页 | 1 条 banner |
| `jk.jsxmzl.com` | `youka_float` | 广告浮窗 | `items: []` |
| `wss.0571xfj.com` | `manga_full_windows` | 漫画全屏弹窗 | 404, `banner不存在` |
| `wss.0571xfj.com` | `manga_float` | 漫画悬浮 | 1 条 |
| `wss.0571xfj.com` | `home_float` | 首页悬浮 | 1 条 |
| `wss.0571xfj.com` | `new_home_mid` | 新首页中间 banner | 1 条 |

成功响应:

```json
{
  "status": "success",
  "timestamp": 1798294720,
  "data": {
    "id": 11,
    "name": "game_home",
    "description": "游戏首页",
    "status": 1,
    "target_type": null,
    "type": 1,
    "items": [
      {
        "id": 35,
        "position_id": 11,
        "item_type": 1,
        "item_type_content": "https://...jpg",
        "item_target_type": 4,
        "item_target_content": "32491",
        "click_count": 0,
        "status": 1,
        "order_num": 7,
        "is_need_login": false
      }
    ]
  }
}
```

不存在时: `{"code":404,"statusCode":404,"status":"error","timestamp":...,"message":"banner不存在"}`

### 7. POST `/Api/Home/getLookRecord`

请求 (`multipart/form-data`):

| 字段 | 示例 | 说明 |
| --- | --- | --- |
| `uid` | `<UID>` | 用户 uid |
| `type` | `0` | 类型 |
| `app_type` | `0` | 应用类型 |
| `page` | `1` | 页码 |
| `pageSize` | `10` | 每页数量 |

响应 `data[]`: 游戏对象 (同 `/v2/api/game/batch` 字段) 外加 `look_id`, `day_down_count`
外层: `state.code == 0`, `pageInfo{total, count, pageCount, page, hasMore}`

### 8. POST `/v2/api/user/home`

请求: 无 body, 只带 header + token.

响应 `code=0`, `data`:

```json
{
  "id": 6676082,
  "nickname": "...",
  "sign": "...",
  "avatar": "",
  "isVip": 0,
  "vipExpiredAt": 0,
  "downloadCount": 19,
  "createdAt": "2025-05-23 00:54:05",
  "counts": {
    "userAppCount": 0,
    "pendingRaiderCount": 27,
    "downCouponCount": 0
  }
}
```

### 9. POST `/Api/Home/getSignInDate`

请求 (`multipart/form-data`): `uid=<UID>`

响应 `data` 为已签到日期字符串数组, 格式 `YYYY-MM-DD`:

```json
{"data":["2026-10-05","2026-10-04", "..."],"state":{"code":0,"msg":"","debugMsg":"","url":""}}
```

> 这是只读查询接口. 真正的签到写接口 `/Api/Home/signIn` 本次抓包没有出现 (当前 `YouKa.py` 用了这个路径), 抓到的只有查询日期和签到规则.

### 10. POST `/Api/Public/pageContent`

请求 (`multipart/form-data`): `type=10` (签到规则页)

响应: `data.content` 为 HTML, `state.code == 0`.

抓包内容解析出的连续签到规则:

| 连续天数 | 奖励 |
| --- | --- |
| 5 天 | 1 下载券 |
| 7 天 | 1 下载券 |
| 15 天 | 2 下载券 |
| 50 天 | 10 下载券 |
| 80 天 | 10 下载券 |
| 90 天 | 10 下载券 |
| 120 天 | 10 下载券 |
| 140 天 | 10 下载券 |
| 150 天 | 10 下载券 |
| 160 天 | 10 积分 |
| 180 天 | 20 积分 |

### 11. GET `/v2/api/user/settings`

请求: GET, 只带 header + token.

响应 `code=0`, `data`:

| 字段 | 说明 |
| --- | --- |
| `authToken` | JWT (Authing 风格, 含 `source_id`, `inbox_id`, `exp`) |
| `chatToken` | 聊天 token |
| `websiteToken` | 官网 / 客服 token |

### 12. POST `/v2/api/user/getUserNewNoticeCount`

请求: 无 body, 只带 header + token.

响应: `{"code":0,"data":{"14":0,"15":0}}` (key 为通知分类 id, value 为未读数)

### 13. POST `/Api/Home/getLeaderboard`

请求 (`multipart/form-data`):

| 字段 | 示例 |
| --- | --- |
| `type` | `2` |
| `page` | `1` |
| `pageSize` | `5` |

抓包中该接口未携带 token.

响应: `data[]` 游戏对象 (含 `labels[]`), `state.code == 0`, `pageInfo{total, count, pageCount, page, hasMore}`

### 14. POST `/Api/Home/getAppLabel`

请求 (`multipart/form-data`): `type=0`, `page=1`, `pageSize=1000`

抓包中未携带 token.

响应: `data[]` 为 `{id, name}` 标签数组, 例如 `{"id":"64","name":"游咔精翻"}`, `state.code == 0`

### 15. POST `/Api/Home/getBigPicApp`

请求 (`multipart/form-data`): `page=1`, `pageSize=10`

抓包中未携带 token.

响应: `data[]` 游戏对象, `state.code == 0`, `pageInfo{total, count, pageCount, page, hasMore}`

### 16. POST `/Api/Home/showSwitch`

请求: POST, 无 body, 只要 `user-agent: OkHttp`, 无 token.

响应 `data` 为全局配置键值. 抓包出现的字段:

| 字段 | 示例 / 说明 |
| --- | --- |
| `ad` / `app_info_ad` / `daka_ad` / `home_ad` / `home_list_ad` / `start_page_ad` / `task_video_ad` | `Y` / `N` 广告开关 |
| `signin_open` | `Y` 签到开关 |
| `down_app_model` | `2` |
| `dec_integral` | `5` |
| `gonggao_open` / `gonggao_content` / `gonggao_active_id` | 公告内容 |
| `share_title` / `share_desc` / `share_icon` / `share_url` | 分享信息 |
| `yx_image_host` | `tp.hnzwxt.net,yxtp.zccsgsw.com` |
| `mh_image_host` | `bilibili-img.djjaj.com,mhtp.zccsgsw.com` |
| `dm_image_host` | `youku-video.antpolymer.com` |
| `video_url` | `http://yk.jvw.so/` |
| `customer_service_url` | `https://www.you.vip/` |
| `global_verify_human` / `global_verify_human_qcloud_app_id` | 人机校验开关 / 腾讯验证码 appid |
| `enable_phone_code_login` | `Y` |
| `register_mode` | `1` |
| `open_video` / `upload_page` | `N` |
| `yk_social_comment_task_integral` / `yk_social_comment_task_keyword` | 社区评论任务积分 / 关键词 |
| `integral_invite` | `Y` |

---

## 三、漫画 / 视频 / 账号接口 (wss.0571xfj.com)

Base URL: `https://wss.0571xfj.com`

### 摘要

| # | 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- | --- |
| 1 | GET | `/api/banner/getBanner` | 可选 | Banner (name 见主站第 6 节) |
| 2 | GET | `/api/user/cartoon` | 带 token | 卡通用户信息 |
| 3 | GET | `/api/user/manga` | 带 token | 漫画用户信息 |
| 4 | POST | `/api/login` | 未带 token | 验证码登录 |
| 5 | POST | `/api/verify-code` | 未带 token | 发送验证码 |
| 6 | GET | `/api/manga/getList` | 未带 token | 漫画列表 |
| 7 | GET | `/api/cartoon/getRecommend` | 未带 token | 卡通推荐 |
| 8 | GET | `/api/setting/appVersion` | 未带 token | 版本检查 |
| 9 | POST | `/api/cartoon/search` | 未带 token | 卡通搜索 |
| 10 | POST | `/api/cartoon/discover` | 未带 token | 卡通发现页 |

### 1. GET `/api/banner/getBanner`

见主站第 6 节, 参数 `name` 可取 `manga_full_windows`, `manga_float`, `home_float`, `new_home_mid`.

### 2. GET `/api/user/cartoon`

请求: GET, 带 header + token.

响应:

```json
{
  "status": "success",
  "timestamp": 1798294462,
  "data": {
    "id": 4158906,
    "name": "...",
    "points": 0,
    "is_vip": false,
    "vip_expire_time": 1747958765,
    "is_check_in": false
  }
}
```

### 3. GET `/api/user/manga`

响应结构同 `/api/user/cartoon`, 但 `is_vip` / `vip_expire_time` 为漫画会员状态.
抓包中 `is_vip: true`, `vip_expire_time: 1840636800`.

### 4. POST `/api/login`

请求 (`multipart/form-data`):

| 字段 | 示例 | 说明 |
| --- | --- | --- |
| `identity` | `<EMAIL>` | 邮箱 / 手机号 |
| `code` | `<CODE>` | 验证码 |
| `type` | `code` | 登录方式 |

响应 `state.code == 0`, `data`:

```json
{
  "uid": "6676082",
  "cartoon_uid": "4158906",
  "email": "<EMAIL>",
  "name": "...",
  "grade_id": 1,
  "grade_name": "Lv1",
  "share_code": "ebNjY3NjA4Mg",
  "token": "<TOKEN>",
  "is_sign": 0,
  "day_appdown": {"usecount": "0", "day_appdown_count": "10", "share_count": 0, "sum_count": 10},
  "share_url": "y.xyz?invite=ebNjY3NjA4Mg",
  "return_reward_given": 0,
  "return_reward_message": ""
}
```

> 主站 `jk.jsxmzl.com` 和 `wss` 共用这个 `token`.

### 5. POST `/api/verify-code`

请求 (`multipart/form-data`):

| 字段 | 示例 |
| --- | --- |
| `receiver` | `<EMAIL>` |
| `receiver_type` | `email` |
| `theme` | `1` |

响应: `{"status":"success","timestamp":...,"data":{"result":"success"}}`

### 6. GET `/api/manga/getList`

Query:

| 字段 | 示例 | 说明 |
| --- | --- | --- |
| `page` | `1` | 页码 |
| `type_id` | 空 | 分类 id, 空为全部 |
| `size` | `10` | 每页数量 |
| `orderType` | `art_time_add` / `art_time` | 排序字段 |
| `orderBy` | `desc` | 排序方向 |

抓包中未带 token.

响应 `status=success`, `data[]` 漫画对象:

`id`, `author`, `title`, `pic`, `thumb`, `pic_slide`, `type_id`, `time`, `lock`, `points`, `tag`, `is_end`, `art_lock`, `chapter_count`, `update_time`, `created_time`, `read_num`, `like_num`, `collection_num`, `liked`, `collected`, `free`

### 7. GET `/api/cartoon/getRecommend`

Query:

| 字段 | 示例 |
| --- | --- |
| `size` | `4` |
| `position` | `最佳视频` (URL 编码) |
| `target_type` | `cartoon_video` |

抓包中未带 token.

响应 `data[]` 视频对象:

`id`, `title`, `description`, `tag`, `pic`, `thumb`, `slide`, `type_id`, `time`, `score`, `lock`, `points`, `must_pay`, `read_num`, `like_num`, `collection_num`, `recommend_score`, `comment_num`

### 8. GET `/api/setting/appVersion`

Query: `os_type=2`

响应: `{"status":"success","timestamp":1798294397}` (抓包无 `data`, 说明当前无新版本)

### 9. POST `/api/cartoon/search`

请求 (`multipart/form-data`):

| 字段 | 示例 |
| --- | --- |
| `sort_field` | `update_time` |
| `target_type` | `cartoon_video` |
| `offset` | `0` |
| `size` | `6` |
| `keyword` | 抓包为空, 未提交此字段 |

抓包中未带 token.

响应 `data`:

```json
{
  "keyword": "",
  "total": 15072,
  "size": 6,
  "offset": 0,
  "result": [
    {
      "id": 10129,
      "target_id": 10129,
      "name": "...",
      "tag": "...",
      "type_id": 42,
      "letter": "R",
      "score": 0,
      "hits": 0,
      "count_like": 1,
      "count_collect": 4251,
      "count_look": 237,
      "is_end": 1,
      "chapter_count": 1,
      "author": "",
      "data": {"pic": "https://...", "pic_thumb": "https://..."},
      "must_look": 0,
      "must_pay": 0,
      "update_time": 1798270762,
      "vote_up_count": 60,
      "vote_down_count": 0,
      "create_at": 0,
      "recommend_score": 0,
      "comment_count": 0
    }
  ]
}
```

### 10. POST `/api/cartoon/discover`

请求 (`multipart/form-data`):

| 字段 | 示例 |
| --- | --- |
| `refresh` | `1` |
| `target_type` | `cartoon_video` |
| `size` | `18` |

抓包中未带 token.

响应 `data`:

```json
{
  "ids": [10129, 10130, "..."],
  "total": 18,
  "size": "18",
  "last_id": "",
  "result": [
    {
      "id": 10129,
      "target_id": 10129,
      "name": "...",
      "tag": "",
      "type_id": 42,
      "letter": "R",
      "score": "0.0",
      "count_like": 1,
      "count_collect": 4251,
      "count_look": 237,
      "is_end": 1,
      "chapter_count": 1,
      "data": {"pic": "https://...", "pic_thumb": "https://..."},
      "must_look": 0,
      "must_pay": 0,
      "update_time": 1798270762,
      "vote_up_count": 60,
      "vote_down_count": 0,
      "create_at": 0,
      "recommend_score": 0,
      "comment_count": 0
    }
  ]
}
```

---

## 四、社区 / 签到接口 (spp.szxmzjshjz.com)

Base URL: `https://spp.szxmzjshjz.com/api/mobile/index.php`

所有接口都需要 `authorization: Bearer <TOKEN>` 和 `accept: application/json`.

### 摘要

| # | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 1 | GET | `/me/level` | 经验 / 等级 / 成长任务 |
| 2 | GET | `/checkin/calendar` | 某月签到日历 |
| 3 | POST | `/checkin/do` | 执行签到 |
| 4 | GET | `/checkin/status` | 签到状态 |
| 5 | POST | `/checkin/history/sync` | 同步历史签到 |
| 6 | GET | `/checkin/makeup-cards` | 补签卡列表 |
| 7 | GET | `/forums/tree` | 论坛板块树 |
| 8 | GET | `/threads/ranking` | 帖子排行榜 |
| 9 | GET | `/reward/threads` | 悬赏帖列表 |
| 10 | GET | `/forum/threads/recommended` | 推荐帖子流 |
| 11 | GET | `/notifications/count` | 通知数量 |
| 12 | GET | `/my/profile` | 个人资料 |

### 1. GET `/me/level`

响应 `data`:

`experience`, `current_level`,
`levels[]{level, name, min_experience, unlock_text, badge_url, locked_badge_url}`,
`tasks[]{key, title, experience, kind, completed, earned_experience, action}`

### 2. GET `/checkin/calendar`

Query: `month=YYYYMM` (例如 `202612`)

响应 `data`:

`uid`, `month`, `days_in_month`, `checked_count`, `checked_dates[]` (如 `20261226`),
`records{ "20261226": { id, uid, username, date, created_at, kind, reward, streak, note } }`

### 3. POST `/checkin/do`

请求: `content-type: application/json`, body `{}`

响应 `data`:

```json
{
  "checked_in": true,
  "duplicate": false,
  "awarded_experience": 55,
  "growth_changed": true,
  "reward": 2,
  "record": {
    "id": 338, "uid": 6676082, "date": "20261226",
    "created_at": 1798294494, "kind": "normal", "reward": 2, "streak": 1, "note": ""
  },
  "status": {
    "uid": 6676082, "date": "20261226", "checked_in": true, "has_record_today": true,
    "today": {}, "streak": 1, "total_days": 249, "next_reward": 2,
    "first_checkin_date": "20250523", "history_sync_state": "synced",
    "earned_streak_bonus": false, "xp_streak": 1, "streak_rewards": []
  }
}
```

### 4. GET `/checkin/status`

响应 `data`:

`uid`, `date`, `checked_in`, `has_record_today`, `today`, `streak`, `total_days`, `next_reward`, `first_checkin_date`, `history_sync_state` (`synced` / `pending`), `earned_streak_bonus`, `xp_streak`,
`streak_rewards[]{reward_id, days, reward_type, quantity, title, state}`

抓包中的累计签到天数示例: `total_days: 248`. 明日奖励 `next_reward: 2`.

### 5. POST `/checkin/history/sync`

请求: `content-type: application/json`, body `{}`

响应: `{"code":200,"message":"ok","data":{"state":"synced"},"request_id":"..."}`

### 6. GET `/checkin/makeup-cards`

Query: `state=available`, `page=1`, `per_page=1`

响应 `data`:

```json
{
  "items": [],
  "has_more": false,
  "counts": {"total": 0, "used": 0, "unused": 0, "available": 0, "expired": 0},
  "available_count": 0
}
```

### 7. GET `/forums/tree`

响应 `data.forums[]`:

`fid`, `name`, `type`, `parent_id`, `threads`, `posts`, `today_posts`, `description`, `icon`, `banner`, `last_post{tid, subject, time, author}`, `children[]`

### 8. GET `/threads/ranking`

Query: `period=week`, `page=1`, `per_page=10`, `message_format=raw`

响应 `data`:

`forum`, `page`, `per_page`, `has_more`,
`threads[]{actions, edited_at, typeid, review_status, tid, fid, subject, message, author, author_id, author_level, is_following_author, avatar, created_at, updated_at, last_poster, views, replies, digest, display_order, highlight, attachment, favorites, recommends, recommend_add, heats, special, closed, price, need_pay, resource_refs, message_delta, message_text, like_count, dislike_count, liked, disliked}`,
`ranking{period, timezone, since, until, as_of, scope, window, time_field, score, score_scope, cache_ttl, rank_limit}`

### 9. GET `/reward/threads`

Query: `sort=hot`, `has_reward=0`, `page=1`, `per_page=10`, `message_format=raw`

响应 `data` 结构同 `/threads/ranking`, 帖子对象多 `reward_solved`, `best_answer`.

### 10. GET `/forum/threads/recommended`

Query: `message_format=raw`, `page=1`, `per_page=20`, `orderby=dateline`, `typeid=0`, `recommendation_id=<推荐批次id>`

响应 `data`:

`forum`, `page`, `per_page`, `has_more`,
`recommendation_scene` (抓包为 `plaza`), `recommendation_id`, `recommendation_expires_at`,
`threads[]` (结构同排行接口)

### 11. GET `/notifications/count`

响应: `{"code":200,"message":"ok","data":{"new":0,"total":0},"request_id":"..."}`

### 12. GET `/my/profile`

响应 `data`:

`uid`, `username`, `email`, `group_id`, `is_moderator`, `avatar`, `threads`, `posts`, `friends`, `regdate`, `lastvisit`,
`profile{bio, gender, birthyear, birthmonth, birthday, location}`,
`credits`, `integral`, `community_level{level, name, badge_url}`, `following`, `followers`,
`relation{is_self, follow{uid, following, followed_by, mutual, blocking, blocked_by}}`, `managed_forums[]`

---

## 五、接口速查表

| 域名 | 方法 | 路径 | 鉴权 | 请求格式 |
| --- | --- | --- | --- | --- |
| `api.hlby888.com` | GET | `/gen.php` | 无 | - |
| `www.62v.net` | POST | `/auth/index.php` | 无 | form-urlencoded |
| `jk.jsxmzl.com` | GET | `/v2/api/game/batch` | 带 token | query: ids |
| `jk.jsxmzl.com` | POST | `/Api/User/getUserHome` | 带 token | multipart: uid, fuid |
| `jk.jsxmzl.com` | POST | `/Api/Novel/getUserIntegral` | 带 token | multipart: uid |
| `jk.jsxmzl.com` | POST | `/v2/api/recommend/getTaggingAppList` | 带 token | 无 body |
| `jk.jsxmzl.com` | POST | `/Api/Home/getEssenceComment` | 可选 | multipart: page, pageSize |
| `jk.jsxmzl.com` | GET | `/v2/api/banner/getBanner` | 可选 | query: name |
| `jk.jsxmzl.com` | POST | `/Api/Home/getLookRecord` | 带 token | multipart: uid, type, app_type, page, pageSize |
| `jk.jsxmzl.com` | POST | `/v2/api/user/home` | 带 token | 无 body |
| `jk.jsxmzl.com` | POST | `/Api/Home/getSignInDate` | 带 token | multipart: uid |
| `jk.jsxmzl.com` | POST | `/Api/Public/pageContent` | 带 token | multipart: type |
| `jk.jsxmzl.com` | GET | `/v2/api/user/settings` | 带 token | - |
| `jk.jsxmzl.com` | POST | `/v2/api/user/getUserNewNoticeCount` | 带 token | 无 body |
| `jk.jsxmzl.com` | POST | `/Api/Home/getLeaderboard` | 未带 token | multipart: type, page, pageSize |
| `jk.jsxmzl.com` | POST | `/Api/Home/getAppLabel` | 未带 token | multipart: type, page, pageSize |
| `jk.jsxmzl.com` | POST | `/Api/Home/getBigPicApp` | 未带 token | multipart: page, pageSize |
| `jk.jsxmzl.com` | POST | `/Api/Home/showSwitch` | 未带 token | 无 body |
| `wss.0571xfj.com` | GET | `/api/banner/getBanner` | 可选 | query: name |
| `wss.0571xfj.com` | GET | `/api/user/cartoon` | 带 token | - |
| `wss.0571xfj.com` | GET | `/api/user/manga` | 带 token | - |
| `wss.0571xfj.com` | POST | `/api/login` | 未带 token | multipart: identity, code, type |
| `wss.0571xfj.com` | POST | `/api/verify-code` | 未带 token | multipart: receiver, receiver_type, theme |
| `wss.0571xfj.com` | GET | `/api/manga/getList` | 未带 token | query: page, type_id, size, orderType, orderBy |
| `wss.0571xfj.com` | GET | `/api/cartoon/getRecommend` | 未带 token | query: size, position, target_type |
| `wss.0571xfj.com` | GET | `/api/setting/appVersion` | 未带 token | query: os_type |
| `wss.0571xfj.com` | POST | `/api/cartoon/search` | 未带 token | multipart: sort_field, target_type, offset, size, keyword? |
| `wss.0571xfj.com` | POST | `/api/cartoon/discover` | 未带 token | multipart: refresh, target_type, size |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/me/level` | Bearer | - |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/checkin/calendar` | Bearer | query: month |
| `spp.szxmzjshjz.com` | POST | `/api/mobile/index.php/checkin/do` | Bearer | JSON: {} |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/checkin/status` | Bearer | - |
| `spp.szxmzjshjz.com` | POST | `/api/mobile/index.php/checkin/history/sync` | Bearer | JSON: {} |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/checkin/makeup-cards` | Bearer | query: state, page, per_page |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/forums/tree` | Bearer | - |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/threads/ranking` | Bearer | query: period, page, per_page, message_format |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/reward/threads` | Bearer | query: sort, has_reward, page, per_page, message_format |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/forum/threads/recommended` | Bearer | query: message_format, page, per_page, orderby, typeid, recommendation_id |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/notifications/count` | Bearer | - |
| `spp.szxmzjshjz.com` | GET | `/api/mobile/index.php/my/profile` | Bearer | - |
