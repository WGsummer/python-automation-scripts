#!/usr/bin/env python3
"""
Nginx 日志分析脚本
功能：提取访问 TOP10 的 IP、URL，识别异常请求
作者：运维老王
"""
import re
from collections import Counter
from datetime import datetime

def analyze_nginx_log(log_file, top_n=10):
    """分析 Nginx 日志"""
    
    # 正则表达式匹配日志行
    log_pattern = r'(\d+\.\d+\.\d+\.\d+).*?"(GET|POST|PUT|DELETE)\s+([^\s]+).*?"\s+(\d{3})'
    
    ip_counter = Counter()
    url_counter = Counter()
    error_requests = []
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.search(log_pattern, line)
            if match:
                ip, method, url, status = match.groups()
                ip_counter[ip] += 1
                url_counter[url] += 1
                
                # 记录错误请求（4xx 和 5xx）
                if status.startswith(('4', '5')):
                    error_requests.append({
                        'ip': ip,
                        'method': method,
                        'url': url,
                        'status': status,
                        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
    
    # 输出结果
    print("=" * 60)
    print(f"📊 Nginx 日志分析报告")
    print("=" * 60)
    
    print(f"\n🔝 访问 TOP{top_n} IP:")
    for ip, count in ip_counter.most_common(top_n):
        print(f"  {ip}: {count} 次")
    
    print(f"\n🔝 访问 TOP{top_n} URL:")
    for url, count in url_counter.most_common(top_n):
        print(f"  {url}: {count} 次")
    
    print(f"\n⚠️ 错误请求数：{len(error_requests)}")
    if error_requests:
        print("\n最近 5 条错误请求:")
        for req in error_requests[:5]:
            print(f"  [{req['status']}] {req['method']} {req['url']} (IP: {req['ip']})")
    
    return {
        'top_ips': ip_counter.most_common(top_n),
        'top_urls': url_counter.most_common(top_n),
        'error_count': len(error_requests),
        'errors': error_requests
    }

if __name__ == '__main__':
    import sys
    log_file = sys.argv[1] if len(sys.argv) > 1 else '/var/log/nginx/access.log'
    analyze_nginx_log(log_file)
