#!/usr/bin/env python3
"""
服务器健康检查脚本
功能：批量检查服务器资源使用情况，自动告警
作者：运维老王
"""
import paramiko
from datetime import datetime

# 服务器列表（请根据实际情况修改）
SERVERS = [
    {'host': '192.168.1.10', 'username': 'root', 'password': 'xxx'},
    {'host': '192.168.1.11', 'username': 'root', 'password': 'xxx'},
    # ... 更多服务器
]

# 告警阈值
THRESHOLDS = {
    'cpu': 80,    # CPU 使用率 > 80% 告警
    'memory': 85, # 内存使用率 > 85% 告警
    'disk': 90    # 磁盘使用率 > 90% 告警
}

def check_server(server):
    """检查单台服务器"""
    try:
        # SSH 连接
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=server['host'],
            username=server['username'],
            password=server['password'],
            timeout=5
        )
        
        # 执行检查命令
        commands = {
            'cpu': "top -bn1 | grep 'Cpu(s)' | awk '{print $2 + $4}'",
            'memory': "free | grep Mem | awk '{printf \"%.2f\", $3/$2 * 100}'",
            'disk': "df -h / | tail -1 | awk '{print $5}' | tr -d '%'"
        }
        
        result = {'host': server['host'], 'status': 'OK', 'alerts': []}
        
        for metric, cmd in commands.items():
            stdin, stdout, stderr = client.exec_command(cmd)
            value = float(stdout.read().decode().strip())
            result[metric] = value
            
            # 检查是否超过阈值
            if value > THRESHOLDS[metric]:
                result['alerts'].append(f"{metric.upper()} 使用率过高：{value}%")
                result['status'] = 'WARNING'
        
        client.close()
        return result
        
    except Exception as e:
        return {
            'host': server['host'],
            'status': 'ERROR',
            'error': str(e)
        }

def health_check_all():
    """检查所有服务器"""
    print("=" * 60)
    print(f"🏥 服务器健康检查报告 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    results = []
    for server in SERVERS:
        result = check_server(server)
        results.append(result)
        
        # 打印结果
        status_icon = {'OK': '✅', 'WARNING': '⚠️', 'ERROR': '❌'}
        print(f"\n{status_icon.get(result['status'], '❓')} {result['host']}")
        
        if result['status'] == 'OK':
            print(f"  CPU: {result.get('cpu', 'N/A')}% | 内存：{result.get('memory', 'N/A')}% | 磁盘：{result.get('disk', 'N/A')}%")
        elif result['status'] == 'WARNING':
            for alert in result['alerts']:
                print(f"  ⚠️ {alert}")
        else:
            print(f"  错误：{result.get('error', '未知错误')}")
    
    # 统计
    ok_count = sum(1 for r in results if r['status'] == 'OK')
    warning_count = sum(1 for r in results if r['status'] == 'WARNING')
    error_count = sum(1 for r in results if r['status'] == 'ERROR')
    
    print(f"\n📊 汇总：✅ {ok_count} 正常 | ⚠️ {warning_count} 告警 | ❌ {error_count} 错误")
    
    return results

if __name__ == '__main__':
    health_check_all()
