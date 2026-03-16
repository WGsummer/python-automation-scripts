# Python 运维自动化脚本

> 做了 16 年运维，我用这 5 个 Python 脚本把加班时间减少了 80%

**作者：** 运维老王  
**首发：** [掘金 - 运维人如何用 Python 自动化提升 10 倍效率](https://juejin.cn/post/7616173301250900014)

---

## 📦 脚本列表

| 脚本 | 功能 | 依赖 |
|------|------|------|
| `1_nginx_log_analyzer.py` | Nginx 日志分析，提取 TOP IP/URL | 无 |
| `2_server_health_check.py` | 批量服务器健康检查（CPU/内存/磁盘） | paramiko |
| `3_batch_deploy.py` | 批量滚动部署应用 | paramiko |
| `4_mysql_backup.py` | MySQL 数据库备份 + S3 上传 | boto3 |
| `5_ssl_monitor.py` | SSL 证书到期监控 + 邮件告警 | 无 |

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置参数

每个脚本顶部都有配置区域，根据实际情况修改：

```python
# 示例：服务器健康检查脚本
SERVERS = [
    {'host': '192.168.1.10', 'username': 'root', 'password': 'xxx'},
    {'host': '192.168.1.11', 'username': 'root', 'password': 'xxx'},
]

THRESHOLDS = {
    'cpu': 80,
    'memory': 85,
    'disk': 90
}
```

### 3. 运行脚本

```bash
# Nginx 日志分析
python 1_nginx_log_analyzer.py /var/log/nginx/access.log

# 服务器健康检查
python 2_server_health_check.py

# 批量部署
python 3_batch_deploy.py

# 数据库备份
python 4_mysql_backup.py

# SSL 证书检查
python 5_ssl_monitor.py
```

---

## ⏰ 定时任务配置

### Cron 方式

```bash
# 编辑 crontab
crontab -e

# 每天早上 8 点检查服务器健康
0 8 * * * /usr/bin/python3 /path/to/2_server_health_check.py

# 每天凌晨 2 点备份数据库
0 2 * * * /usr/bin/python3 /path/to/4_mysql_backup.py

# 每周一上午 9 点检查 SSL 证书
0 9 * * 1 /usr/bin/python3 /path/to/5_ssl_monitor.py
```

### APScheduler 方式

```python
from apscheduler.schedulers.blocking import BlockingScheduler
from 2_server_health_check import health_check_all

scheduler = BlockingScheduler()
scheduler.add_job(health_check_all, 'cron', hour=8, minute=0)
scheduler.start()
```

---

## 🔒 安全建议

1. **敏感信息使用环境变量**
   ```bash
   export DB_PASSWORD='your_password'
   export AWS_ACCESS_KEY_ID='your_key'
   export AWS_SECRET_ACCESS_KEY='your_secret'
   ```

2. **脚本权限设置**
   ```bash
   chmod 700 *.py
   ```

3. **日志记录**
   ```bash
   python script.py >> /var/log/script.log 2>&1
   ```

---

## 📖 详细教程

完整使用教程和最佳实践请查看掘金文章：
[做了 16 年运维，我用这 5 个 Python 脚本把加班时间减少了 80%](https://juejin.cn/post/7616173301250900014)

---

## 💬 交流

有问题欢迎在掘金文章评论区留言，或者关注我的掘金账号获取更多运维自动化实战技巧！

**关注方式：** 掘金搜索「运维老王」

---

## 📄 许可

本代码仅供学习交流，转载请注明出处。
