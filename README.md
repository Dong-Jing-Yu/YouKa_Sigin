# 游咔签到

支持青龙面板。

## 青龙订阅

| 项目 | 填写 |
| --- | --- |
| 链接 | https://github.com/Dong-Jing-Yu/YouKa_Sigin.git |
| 分支 | main |
| 白名单 | main |
| 依赖文件 | YouKa |

> 白名单留空会把 YouKa.py, test_youka.py 也建成定时任务。

1. 依赖管理 → Python3 安装 `requests`
2. 环境变量添加 `YOUKA_TOKENS`，多账号可用 `&`、逗号或换行分隔
3. 默认每天 8:05 运行


## api来源于,官方app抓包

| 类目 | 属性 |
| --- | --- |
| 包名 | `com.youka.cc` |
| 版本号 | `6.0.0 (600)` |
| SHA256 | `a25b7038b693caf56f38a4de19800000` |


| 连续天数 | 奖励 |
| --- | --- |
| 5 | 1 张下载券 |
| 7 | 1 张下载券 |
| 15 | 2 张下载券 |
| 50 | 10 张下载券 |
| 80 | 10 张下载券 |
| 90 | 10 张下载券 |
| 120 | 10 张下载券 |
| 140 | 10 张下载券 |
| 150 | 10 张下载券 |
| 160 | 10 积分 |
| 180 | 20 积分 |


## 本地运行

```
pip install requests
YOUKA_TOKENS=你的token python3 main.py
```

## 测试脚本

只读检查 token 和接口连通性, 不会触发签到:

```
YOUKA_TOKENS=你的token python3 test_youka.py
```

真实执行一次签到:

```
YOUKA_TOKENS=你的token python3 test_youka.py --sign
```


