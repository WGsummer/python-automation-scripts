#!/usr/bin/env python3
"""
SSL 证书监控脚本
功能：检查证书到期时间，提前 30 天邮件提醒
作者：运维老王
"""
import ssl
import socket
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.header import Header
import os

# 域名列表（请根据实际情况修改）
DOMAINS = [
    'example.com',
    'api.example.com',
    'www.example.com'
]

# 邮件配置（请根据实际情况修改）
EMAIL_CONFIG = {
    'smtp_server': 'smtp.qq.com',
    'smtp_port': 465,
    'from_addr': 'alert@example.com',
    'password': os.getenv('EMAIL_PASSWORD'),  # 建议使用环境变量
    'to_addrs': ['admin@example.com']
}

def check_ssl_cert(domain, port=443):
    """检查 SSL 证书"""
    context = ssl.create_default_context()
    
    with socket.create_connection((domain, port)) as sock:
        with context.wrap_socket(sock, server_hostname=domain) as ssock:
            cert = ssock.getpeercert()
            not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y GMT')
            
            days_left = (not_after - datetime.utcnow()).days
            
            return {
                'domain': domain,
                'expire_date': not_after,
                'days_left': days_left,
                'status': 'OK' if days_left > 30 else 'WARNING'
            }

def send_alert_email(cert_info):
    """发送告警邮件"""
    subject = f"⚠️ SSL 证书即将到期 - {cert_info['domain']}"
    
    body = f"""
尊敬的运维团队：

域名 {cert_info['domain']} 的 SSL 证书即将到期！

📅 到期时间：{cert_info['expire_date'].strftime('%Y-%m-%d')}
⏰ 剩余天数：{cert_info['days_left']} 天

请尽快续期，避免服务中断！

---
自动化监控系统
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['From'] = Header("SSL 监控", 'utf-8')
    msg['To'] = Header("运维团队", 'utf-8')
    msg['Subject'] = Header(subject, 'utf-8')
    
    with smtplib.SMTP_SSL(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
        server.login(EMAIL_CONFIG['from_addr'], EMAIL_CONFIG['password'])
        server.sendmail(
            EMAIL_CONFIG['from_addr'],
            EMAIL_CONFIG['to_addrs'],
            msg.as_string()
        )
    
    print(f"📧 已发送告警邮件到 {EMAIL_CONFIG['to_addrs']}")

def main():
    print("=" * 60)
    print(f"🔒 SSL 证书检查 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    for domain in DOMAINS:
        try:
            cert_info = check_ssl_cert(domain)
            
            status_icon = {'OK': '✅', 'WARNING': '⚠️'}
            print(f"\n{status_icon.get(cert_info['status'], '❓')} {domain}")
            print(f"  到期时间：{cert_info['expire_date'].strftime('%Y-%m-%d')}")
            print(f"  剩余天数：{cert_info['days_left']} 天")
            
            if cert_info['status'] == 'WARNING':
                send_alert_email(cert_info)
                
        except Exception as e:
            print(f"\n  ❌ {domain} 检查失败：{e}")
    
    print("\n✅ 检查完成")

if __name__ == '__main__':
    main()
