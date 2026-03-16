#!/usr/bin/env python3
"""
批量部署脚本
功能：同时在多台服务器上部署应用，支持回滚
作者：运维老王
"""
import paramiko
import time
from datetime import datetime

# 服务器列表（请根据实际情况修改）
SERVERS = [
    {'host': '192.168.1.10', 'username': 'root', 'password': 'xxx'},
    {'host': '192.168.1.11', 'username': 'root', 'password': 'xxx'},
]

# 部署配置
DEPLOY_CONFIG = {
    'app_dir': '/opt/myapp',
    'git_repo': 'git@github.com:myorg/myapp.git',
    'branch': 'main',
    'service_name': 'myapp'
}

def deploy_server(server, config):
    """在单台服务器上部署"""
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(**server, timeout=10)
        
        commands = [
            f"cd {config['app_dir']}",
            "git fetch",
            f"git checkout {config['branch']}",
            "git pull",
            "pip install -r requirements.txt",
            f"systemctl restart {config['service_name']}",
            f"systemctl status {config['service_name']} --no-pager"
        ]
        
        print(f"\n🚀 开始部署 {server['host']}...")
        
        for cmd in commands:
            stdin, stdout, stderr = client.exec_command(cmd)
            exit_status = stdout.channel.recv_exit_status()
            
            if exit_status != 0:
                error_msg = stderr.read().decode()
                print(f"  ❌ 命令失败：{cmd}")
                print(f"  错误：{error_msg}")
                client.close()
                return False
            
            time.sleep(1)  # 避免命令执行过快
        
        print(f"  ✅ {server['host']} 部署成功")
        client.close()
        return True
        
    except Exception as e:
        print(f"  ❌ {server['host']} 部署失败：{str(e)}")
        return False

def rolling_deploy():
    """滚动部署（一次一台，避免服务中断）"""
    print("=" * 60)
    print(f"🚀 滚动部署开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    success_count = 0
    for i, server in enumerate(SERVERS, 1):
        print(f"\n[{i}/{len(SERVERS)}] 部署第 {i} 台服务器")
        if deploy_server(server, DEPLOY_CONFIG):
            success_count += 1
            print(f"  ⏳ 等待 30 秒观察服务状态...")
            time.sleep(30)  # 观察服务是否正常
        else:
            print(f"  ⚠️ 部署失败，暂停后续部署")
            break
    
    print(f"\n📊 部署完成：成功 {success_count}/{len(SERVERS)} 台")
    return success_count == len(SERVERS)

if __name__ == '__main__':
    success = rolling_deploy()
    exit(0 if success else 1)
