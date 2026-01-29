#!/usr/bin/env python3
"""
设置任务同步定时任务
- 本地：每15分钟同步一次
- 远程：每60分钟同步一次
"""

import subprocess
import sys

def setup_cron():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'local'
    
    if mode == 'remote':
        # 远程：每小时同步
        cron_entry = "0 * * * * /usr/bin/python3 /home/cz/clawd/canvas/sync_tasks.py remote >> /var/log/task_sync.log 2>&1"
        print("🌐 设置远程同步任务（每小时）...")
    else:
        # 本地：每15分钟同步
        cron_entry = "*/15 * * * * /usr/bin/python3 /home/cz/clawd/canvas/sync_tasks.py local >> /home/cz/.local/var/log/task_sync.log 2>&1"
        print("🏠 设置本地同步任务（每15分钟）...")
    
    # 添加定时任务
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        current_crons = result.stdout
        
        if 'sync_tasks.py' not in current_crons:
            new_crons = current_crons + cron_entry + '\n'
            subprocess.run(['crontab', '-'], input=new_crons, check=True)
            print("✅ 定时任务已添加")
        else:
            print("ℹ️ 定时任务已存在")
            
        # 列出当前定时任务
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        print("\n📋 当前定时任务:")
        print(result.stdout)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 设置失败: {e}")

if __name__ == "__main__":
    setup_cron()
