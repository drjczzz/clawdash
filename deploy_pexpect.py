#!/usr/bin/env python3
"""使用 pexpect SSH 连接并部署"""

import os
import sys

# 尝试导入 pexpect
try:
    import pexpect
    USE_PEXPECT = True
except ImportError:
    USE_PEXPECT = False
    print("⚠️ pexpect 未安装，尝试安装...")
    os.system("pip3 install pexpect --quiet 2>/dev/null")
    try:
        import pexpect
        USE_PEXPECT = True
    except:
        USE_PEXPECT = False

if not USE_PEXPECT:
    print("❌ 无法安装 pexpect，尝试其他方法...")
    sys.exit(1)

HOST = "8.136.4.213"
USER = "root"
PASSWORD = "Ceshi12345"
REMOTE_DIR = "/var/www/html/dashboard"

def deploy():
    print(f"🔗 连接到 {HOST}...")
    
    try:
        # 上传文件
        print("📤 上传 dashboard.html...")
        child = pexpect.spawn(f'scp -o StrictHostKeyChecking=no /home/cz/clawd/canvas/dashboard.html {USER}@{HOST}:/tmp/')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
        print("✅ 文件上传成功")
        
        # 创建目录并移动文件
        print("📁 创建目录并部署...")
        child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no {USER}@{HOST} "mkdir -p {REMOTE_DIR} && mv /tmp/dashboard.html {REMOTE_DIR}/"')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
        print("✅ 部署完成")
        
        # 检查文件
        child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no {USER}@{HOST} "ls -la {REMOTE_DIR}/"')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
        print(child.before.decode())
        
        print(f"\n🎉 部署完成！")
        print(f"🌐 访问地址: http://{HOST}/dashboard/dashboard.html")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    deploy()
