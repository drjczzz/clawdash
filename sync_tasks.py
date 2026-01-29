#!/usr/bin/env python3
"""
任务数据同步脚本
- 实现基于时间戳的双向同步
- 本地运行：15分钟同步一次
- 远程运行：60分钟同步一次
"""

import json
import os
import requests
import pexpect
from datetime import datetime
from pathlib import Path

# 配置
TASKS_FILE = "/home/cz/clawd/memory/tasks.json"
LOCAL_SYNC_INTERVAL = 15 * 60  # 15分钟
REMOTE_SYNC_INTERVAL = 60 * 60  # 60分钟

# 云端配置
CLOUD_HOST = "8.136.4.213"
CLOUD_API_URL = f"http://{CLOUD_HOST}/api/tasks"
CLOUD_FILE_URL = f"http://{CLOUD_HOST}/dashboard/tasks.json"
CLOUD_USER = "root"
CLOUD_PASSWORD = "Ceshi12345"
CLOUD_FILE_PATH = "/var/www/html/dashboard/tasks.json"

def load_local_tasks():
    """加载本地任务数据"""
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def save_local_tasks(data):
    """保存本地任务数据，并更新时间戳"""
    data['lastUpdated'] = datetime.utcnow().isoformat() + 'Z'
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data

def get_cloud_tasks_via_api():
    """从云端 API 获取任务数据"""
    try:
        response = requests.get(CLOUD_API_URL, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"  ⚠️ API 访问失败: {e}")
    return None

def get_cloud_tasks_via_scp():
    """通过 SCP 下载云端任务数据"""
    try:
        temp_file = "/tmp/cloud_tasks_download.json"
        print(f"  📥 通过 SCP 下载云端数据...")
        child = pexpect.spawn(f'scp -o StrictHostKeyChecking=no {CLOUD_USER}@{CLOUD_HOST}:{CLOUD_FILE_PATH} {temp_file}')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(CLOUD_PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
        
        with open(temp_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"  ⚠️ SCP 下载失败: {e}")
    return None

def upload_to_cloud_via_scp(data):
    """通过 SCP 上传任务数据到云端"""
    try:
        temp_file = "/tmp/tasks_upload.json"
        
        # 保存临时文件
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"  📤 通过 SCP 上传数据到云端...")
        
        # 上传到云端
        child = pexpect.spawn(f'scp -o StrictHostKeyChecking=no {temp_file} {CLOUD_USER}@{CLOUD_HOST}:{CLOUD_FILE_PATH}')
        child.expect(['password:', pexpect.TIMEOUT], timeout=10)
        child.sendline(CLOUD_PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
        
        print("  ✅ 上传成功")
        return True
    except Exception as e:
        print(f"  ❌ 上传失败: {e}")
        return False

def sync_tasks():
    """执行双向同步"""
    print("🔄 开始双向同步...")
    
    # 1. 加载本地数据
    local_data = load_local_tasks()
    if not local_data:
        print("📭 本地无任务数据，下载云端数据...")
        cloud_data = get_cloud_tasks_via_scp()
        if cloud_data:
            save_local_tasks(cloud_data)
            print("✅ 已从云端下载数据")
            return True
        print("❌ 无法获取任何数据")
        return False
    
    local_timestamp = local_data.get('lastUpdated', '')
    print(f"📅 本地时间戳: {local_timestamp}")
    
    # 2. 获取云端数据（优先 API，备用 SCP）
    cloud_data = get_cloud_tasks_via_api()
    if not cloud_data:
        print("⚠️ API 不可用，尝试 SCP...")
        cloud_data = get_cloud_tasks_via_scp()
    
    if not cloud_data:
        print("⚠️ 云端无法访问，使用本地数据上传")
        upload_to_cloud_via_scp(local_data)
        return True
    
    cloud_timestamp = cloud_data.get('lastUpdated', '')
    print(f"☁️ 云端时间戳: {cloud_timestamp}")
    
    # 3. 对比时间戳
    try:
        local_dt = datetime.fromisoformat(local_timestamp.replace('Z', '+00:00')) if local_timestamp else datetime.min
        cloud_dt = datetime.fromisoformat(cloud_timestamp.replace('Z', '+00:00')) if cloud_timestamp else datetime.min
        
        if cloud_dt > local_dt:
            # 云端更新，用云端数据覆盖本地
            print("📥 云端数据更新，下载到本地...")
            save_local_tasks(cloud_data)
            print("✅ 已同步云端到本地")
        elif local_dt > cloud_dt:
            # 本地更新，上传到云端
            print("📤 本地数据更新，上传到云端...")
            upload_to_cloud_via_scp(local_data)
            print("✅ 已同步本地上传")
        else:
            print("✅ 数据已同步，无需操作")
        
        return True
    except Exception as e:
        print(f"❌ 时间戳对比失败: {e}")
        return False

def get_sync_status():
    """获取同步状态"""
    tasks = load_tasks()
    if tasks:
        last_updated = tasks.get('lastUpdated', 'unknown')
        task_count = sum(len(tasks.get('tasks', {}).get(cat, [])) for cat in ['important', 'daily', 'creative'])
        return {
            'status': 'ok',
            'lastUpdated': last_updated,
            'taskCount': task_count
        }
    return {'status': 'empty', 'lastUpdated': 'unknown', 'taskCount': 0}

def load_tasks():
    """加载任务数据"""
    return load_local_tasks()

def main():
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else 'local'
    
    interval = REMOTE_SYNC_INTERVAL if mode == 'remote' else LOCAL_SYNC_INTERVAL
    
    print(f"🔄 任务同步脚本启动 ({mode}模式, 间隔{interval//60}分钟)")
    
    # 执行同步
    sync_success = sync_tasks()
    
    # 显示状态
    status = get_sync_status()
    print(f"\n📊 当前状态: {status['status']}")
    print(f"📅 最后更新: {status['lastUpdated']}")
    print(f"📝 任务数量: {status['taskCount']}")
    
    if sync_success:
        print(f"\n✅ 同步完成！等待 {interval//60} 分钟后再次同步...")
    else:
        print(f"\n⚠️ 同步出现问题，请检查网络连接")

if __name__ == "__main__":
    main()
