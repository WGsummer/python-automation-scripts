#!/usr/bin/env python3
"""
数据库自动备份脚本
功能：备份 MySQL 数据库，压缩并上传到 OSS/S3
作者：运维老王
"""
import subprocess
import os
from datetime import datetime
import boto3  # AWS S3

# 数据库配置（请根据实际情况修改）
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'databases': ['db1', 'db2', 'db3']
}

BACKUP_DIR = '/backup/mysql'
S3_BUCKET = 'my-backup-bucket'
RETENTION_DAYS = 30  # 保留 30 天

def backup_database(db_name):
    """备份单个数据库"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{db_name}_{timestamp}.sql.gz"
    filepath = os.path.join(BACKUP_DIR, filename)
    
    # 确保备份目录存在
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    # 执行备份命令
    cmd = f"mysqldump -h{DB_CONFIG['host']} -u{DB_CONFIG['user']} -p{DB_CONFIG['password']} {db_name} | gzip > {filepath}"
    
    try:
        subprocess.run(cmd, shell=True, check=True)
        print(f"  {db_name} 备份完成：{filename}")
        return filename
    except subprocess.CalledProcessError as e:
        print(f"  {db_name} 备份失败：{e}")
        return None

def upload_to_s3(filepath, bucket):
    """上传到 S3"""
    # 建议使用环境变量存储密钥
    s3 = boto3.client('s3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    
    filename = os.path.basename(filepath)
    s3.upload_file(filepath, bucket, f"mysql/{filename}")
    print(f"☁️ 已上传到 S3: {bucket}/mysql/{filename}")

def cleanup_old_backups():
    """清理过期备份"""
    cutoff_date = datetime.now().timestamp() - (RETENTION_DAYS * 86400)
    
    for filename in os.listdir(BACKUP_DIR):
        filepath = os.path.join(BACKUP_DIR, filename)
        if os.path.getmtime(filepath) < cutoff_date:
            os.remove(filepath)
            print(f"🗑️ 已删除过期备份：{filename}")

def main():
    print("=" * 60)
    print(f"💾 数据库备份开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    for db_name in DB_CONFIG['databases']:
        filename = backup_database(db_name)
        if filename:
            filepath = os.path.join(BACKUP_DIR, filename)
            upload_to_s3(filepath, S3_BUCKET)
    
    cleanup_old_backups()
    
    print("\n 所有备份完成")

if __name__ == '__main__':
    main()
