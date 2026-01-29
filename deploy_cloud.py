#!/usr/bin/env python3
"""部署 Dashboard 到云主机"""

from ftplib import FTP
import os

# 云主机配置
HOST = "8.136.4.213"
USER = "root"
PASSWORD = "Ceshi12345"
REMOTE_DIR = "/var/www/html/dashboard"

# 本地文件
LOCAL_FILES = [
    "/home/cz/clawd/canvas/dashboard.html",
    "/home/cz/clawd/canvas/xiaohongshu_auto.py",
    "/home/cz/clawd/canvas/xiaohongshu.sh",
]

def deploy():
    print(f"🔗 连接到 {HOST}...")
    
    try:
        ftp = FTP(HOST)
        ftp.login(USER, PASSWORD)
        print("✅ FTP 登录成功")
        
        # 创建远程目录
        print(f"📁 创建目录: {REMOTE_DIR}")
        try:
            ftp.mkd(REMOTE_DIR)
            print("✅ 目录创建成功")
        except Exception as e:
            print(f"⚠️ 目录可能已存在: {e}")
        
        # 切换到远程目录
        ftp.cwd(REMOTE_DIR)
        print(f"✅ 进入目录: {ftp.pwd()}")
        
        # 上传文件
        for local_file in LOCAL_FILES:
            if os.path.exists(local_file):
                filename = os.path.basename(local_file)
                print(f"📤 上传 {filename}...")
                with open(local_file, 'rb') as f:
                    ftp.storbinary(f'STOR {filename}', f)
                print(f"✅ 上传成功: {filename}")
            else:
                print(f"❌ 文件不存在: {local_file}")
        
        # 列出文件
        print("\n📂 远程文件列表:")
        ftp.retrlines('LIST')
        
        ftp.quit()
        print("\n🎉 部署完成！")
        print(f"🌐 访问地址: http://{HOST}/dashboard/")
        
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    deploy()
