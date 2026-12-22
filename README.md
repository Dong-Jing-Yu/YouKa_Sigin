# 游咔签到

支持青龙面板。

## 青龙订阅

| 项目 | 填写 |
| --- | --- |
| 链接 | https://github.com/Dong-Jing-Yu/YouKa_Sigin.git |
| 分支 | main |
| 白名单 | main |
| 依赖文件 | YouKa |

> 白名单留空会把 YouKa.py 也建成定时任务。

1. 依赖管理 → Python3 安装 `requests`
2. 环境变量添加 `HANXILU_TOKENS`，多账号可用 `&`、逗号或换行分隔
3. 默认每天 8:05 运行

## 本地运行

```
pip install requests
HANXILU_TOKENS=你的token python3 main.py
```
