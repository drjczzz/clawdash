#!/usr/bin/env python3
"""
查询 Minimax Quota（简化版）
每 15 分钟执行一次
输出格式：
- 剩余 quota: XX%
- 剩余时间: XX%
"""

import subprocess
from datetime import datetime

def check_quota():
    """查询 quota"""
    now = datetime.now()
    
    # 计算时间窗口
    current_window = (now.hour // 5) * 5
    window_start = datetime(now.year, now.month, now.day, current_window, 0, 0)
    window_end = datetime(now.year, now.month, now.day, current_window + 5, 0, 0)
    
    elapsed = (now - window_start).total_seconds() / 18000  # 5小时的百分比 (0-1)
    remaining_time_pct = max(0, min(100, (1 - elapsed) * 100))
    
    # 获取 quota 使用
    result = subprocess.run(
        ['clawdbot', 'status'],
        capture_output=True, text=True, timeout=30
    )
    
    usage_pct = 0
    for line in result.stdout.split('\n'):
        if 'MiniMax-M2.1' in line:
            for part in line.split('│'):
                if '(' in part and '%' in part:
                    try:
                        usage_pct = float(part.split('(')[1].replace(')', '').replace('%', ''))
                        break
                    except:
                        pass
    
    remaining_quota_pct = max(0, 100 - usage_pct)
    
    # 输出报告
    print(f"\n⏰ {now.strftime('%H:%M')} - Quota 检查")
    print(f"  📊 剩余 quota: {remaining_quota_pct:.1f}%")
    print(f"  ⏱️  剩余时间: {remaining_time_pct:.1f}%")
    
    # 关键警告
    if remaining_quota_pct < 20:
        print(f"\n  ⚠️ 剩余 quota 不足 20%！")
        return 'critical'
    elif remaining_quota_pct < 50 and remaining_time_pct > 50:
        print(f"\n  ⚠️ 时间充裕但 quota 消耗过快")
        return 'warning'
    
    return 'normal'

if __name__ == '__main__':
    check_quota()
