#!/bin/bash
# 检查本地Web服务是否有效
# 每2分钟执行一次

PORT=3457
URL="http://localhost:$PORT"

# 检查HTTP响应
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL" 2>/dev/null)

if [ "$HTTP_CODE" != "200" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ 服务异常 (HTTP $HTTP_CODE)，尝试重启..."
    
    # 检查端口是否被占用
    PID=$(lsof -t -i:$PORT 2>/dev/null | head -1)
    if [ -n "$PID" ]; then
        echo "端口被占用 (PID: $PID)，杀掉进程..."
        kill $PID 2>/dev/null
        sleep 2
    fi
    
    # 启动服务
    cd /home/cz/clawd/canvas
    nohup python3 -m http.server $PORT > /tmp/http_server.log 2>&1 &
    sleep 2
    
    # 验证恢复
    NEW_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL" 2>/dev/null)
    if [ "$NEW_CODE" = "200" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ 服务已恢复"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️ 无法恢复，需要人工干预"
        # 发送消息通知（这里应该调用Clawdbot的消息功能）
    fi
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ 服务正常 (HTTP $HTTP_CODE)"
fi
