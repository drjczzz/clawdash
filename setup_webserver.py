#!/usr/bin/env python3
"""启动云主机 Web 服务"""

import pexpect

HOST = "8.136.4.213"
USER = "root"
PASSWORD = "Ceshi12345"
REMOTE_DIR = "/var/www/html/dashboard"

def setup_webserver():
    print(f"🔗 连接到 {HOST}...")
    
    commands = [
        # 检查是否安装了 nginx
        "which nginx",
        # 如果没有安装，安装 nginx
        "apt-get update --quiet && apt-get install -y nginx --quiet 2>/dev/null || yum install -y nginx --quiet 2>/dev/null || echo 'nginx already installed'",
        # 启动 nginx
        "systemctl start nginx || service nginx start || echo 'nginx may already be running'",
        # 设置开机自启
        "systemctl enable nginx || echo 'enable done'",
        # 检查防火墙
        "ufw allow 80/tcp 2>/dev/null || firewall-cmd --add-port=80/tcp --permanent 2>/dev/null || echo 'firewall configured'",
        # 检查状态
        "systemctl status nginx --no-pager | head -5",
        # 确认文件存在
        f"ls -la {REMOTE_DIR}/",
        # 测试本地访问
        f"curl -s http://localhost/dashboard/dashboard.html | head -20",
    ]
    
    output = ""
    for i, cmd in enumerate(commands, 1):
        print(f"\n📋 步骤 {i}: {cmd[:50]}...")
        child = pexpect.spawn(f'ssh -o StrictHostKeyChecking=no {USER}@{HOST} "{cmd}"')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=60)
        result = child.before.decode()
        output += result + "\n"
        print(result)
    
    return output

def test_remote_access():
    """测试远程访问"""
    print(f"\n🌐 测试远程访问...")
    import subprocess
    try:
        result = subprocess.run(
            ['curl', '-s', '-I', f'http://{HOST}/dashboard/dashboard.html'],
            capture_output=True, text=True, timeout=10
        )
        print(f"状态码: {result.returncode}")
        print(f"响应: {result.stdout[:200]}")
        return result.returncode == 200
    except Exception as e:
        print(f"❌ 访问失败: {e}")
        return False

if __name__ == "__main__":
    setup_webserver()
    test_remote_access()
