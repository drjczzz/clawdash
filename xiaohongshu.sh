#!/bin/bash
# 小红书自动化 - Bash 版本
# 使用 Firefox Cookies 进行基本操作

FIREFOX_PROFILE="/home/cz/snap/firefox/common/.mozilla/firefox/9dgo4do1.default"
COOKIES_DB="$FIREFOX_PROFILE/cookies.sqlite"

echo "🔧 小红书自动化助手 (Bash版)"
echo "📂 Firefox Profile: $FIREFOX_PROFILE"

# 检查依赖
check_dependencies() {
    echo "📦 检查依赖..."
    missing=""
    
    if ! command -v sqlite3 &> /dev/null; then
        missing="$missing sqlite3"
    fi
    
    if ! command -v curl &> /dev/null; then
        missing="$missing curl"
    fi
    
    if [ -n "$missing" ]; then
        echo "❌ 缺少依赖: $missing"
        echo "请安装: sudo apt-get install$missing"
        exit 1
    fi
    
    echo "✅ 依赖检查完成"
}

# 从 Firefox 提取小红书 Cookies
extract_cookies() {
    echo "\n📖 提取小红书 Cookies..."
    
    if [ ! -f "$COOKIES_DB" ]; then
        echo "❌ Cookie 文件不存在: $COOKIES_DB"
        return 1
    fi
    
    # 提取 cookies 到临时文件
    sqlite3 -separator $'\t' "$COOKIES_DB" "
        SELECT name, value, host, path, expiry, secure, httpOnly
        FROM moz_cookies
        WHERE host LIKE '%xiaohongshu%'
    " > /tmp/xiaohongshu_cookies.txt 2>/dev/null
    
    cookie_count=$(wc -l < /tmp/xiaohongshu_cookies.txt)
    echo "✅ 找到 $cookie_count 个 Cookies"
    
    return 0
}

# 生成 curl 命令使用的 Cookie 头
generate_cookie_header() {
    local cookie_header=""
    
    while IFS=$'\t' read -r name value host path expiry secure httpOnly; do
        if [ -n "$name" ] && [ -n "$value" ]; then
            if [ -n "$cookie_header" ]; then
                cookie_header="$cookie_header; "
            fi
            cookie_header="${cookie_header}${name}=${value}"
        fi
    done < /tmp/xiaohongshu_cookies.txt
    
    echo "$cookie_header"
}

# 获取用户信息（检查登录状态）
check_login() {
    echo "\n🔐 检查登录状态..."
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        "https://www.xiaohongshu.com/api/web/user/profile" 2>/dev/null)
    
    if echo "$response" | grep -q "user_id"; then
        echo "✅ 已登录！"
        echo "$response" | python3 -m json.tool 2>/dev/null | head -20
        return 0
    else
        echo "❌ 未登录或 Cookie 已过期"
        return 1
    fi
}

# 搜索重庆 coser
search_chongqing_coser() {
    echo "\n🔍 搜索重庆 coser..."
    
    cookie_header=$(generate_cookie_header)
    
    # 搜索 API
    response=$(curl -s -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        "https://www.xiaohongshu.com/api/web/search/suggest?keyword=重庆coser" 2>/dev/null)
    
    echo "✅ 搜索完成"
    echo "$response" | python3 -m json.tool 2>/dev/null | head -50
}

# 获取笔记详情
get_note_detail() {
    local note_id=$1
    
    if [ -z "$note_id" ]; then
        echo "❌ 需要笔记 ID"
        return 1
    fi
    
    echo "\n📝 获取笔记详情: $note_id"
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        "https://www.xiaohongshu.com/api/web/note/detail?note_id=$note_id" 2>/dev/null)
    
    echo "$response" | python3 -m json.tool 2>/dev/null | head -50
}

# 获取笔记列表
get_feed() {
    echo "\n📰 获取关注动态..."
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        "https://www.xiaohongshu.com/api/web/feed" 2>/dev/null)
    
    echo "$response" | python3 -m json.tool 2>/dev/null | head -100
}

# 生成随机评论
generate_comment() {
    local comments=(
        "太棒了！😍"
        "超级喜欢！💕"
        "绝了绝了！✨"
        "美哭了好吗！😭"
        "这个质量绝了！👍"
        "awsl！🔥"
        "太可了！💗"
        "神仙姐姐！🧚‍♀️"
    )
    
    echo "${comments[$RANDOM % ${#comments[@]}]}"
}

# 点赞笔记
like_note() {
    local note_id=$1
    
    if [ -z "$note_id" ]; then
        echo "❌ 需要笔记 ID"
        return 1
    fi
    
    echo "👍 点赞笔记: $note_id"
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -X POST \
        -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        -H "Content-Type: application/json" \
        -d "{\"note_id\":\"$note_id\",\"type\":\"like\"}" \
        "https://www.xiaohongshu.com/api/web/interaction/like" 2>/dev/null)
    
    echo "响应: $response"
}

# 关注用户
follow_user() {
    local user_id=$1
    
    if [ -z "$user_id" ]; then
        echo "❌ 需要用户 ID"
        return 1
    fi
    
    echo "👥 关注用户: $user_id"
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -X POST \
        -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        -H "Content-Type: application/json" \
        -d "{\"user_id\":\"$user_id\"}" \
        "https://www.xiaohongshu.com/api/web/user/follow" 2>/dev/null)
    
    echo "响应: $response"
}

# 评论笔记
comment_note() {
    local note_id=$1
    local comment=${2:-$(generate_comment)}
    
    if [ -z "$note_id" ]; then
        echo "❌ 需要笔记 ID"
        return 1
    fi
    
    echo "💬 评论笔记: $note_id"
    echo "内容: $comment"
    
    cookie_header=$(generate_cookie_header)
    
    response=$(curl -s -X POST \
        -H "Cookie: $cookie_header" \
        -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
        -H "Content-Type: application/json" \
        -d "{\"note_id\":\"$note_id\",\"content\":\"$comment\"}" \
        "https://www.xiaohongshu.com/api/web/interaction/comment" 2>/dev/null)
    
    echo "响应: $response"
}

# 显示帮助
show_help() {
    echo "
🚀 小红书自动化助手 - 使用方法

命令:
  check       - 检查登录状态
  search      - 搜索重庆 coser
  feed        - 获取关注动态
  like <id>   - 点赞笔记
  follow <id> - 关注用户
  comment <id> [内容] - 评论笔记
  note <id>   - 获取笔记详情
  help        - 显示帮助

示例:
  $0 check
  $0 search
  $0 feed
  $0 like 64a8b2c0000000001c03d5f6
  $0 follow 5a123456
  $0 comment 64a8b2c0000000001c03d5f6 太棒了！

注意事项:
  - 需要先在 Firefox 登录小红书
  - Cookie 有效期有限，过期需要重新登录
  - 频繁操作可能触发风控
"
}

# 主程序
main() {
    check_dependencies
    extract_cookies
    
    case "${1:-help}" in
        check)
            check_login
            ;;
        search)
            search_chongqing_coser
            ;;
        feed)
            get_feed
            ;;
        like)
            like_note "$2"
            ;;
        follow)
            follow_user "$2"
            ;;
        comment)
            comment_note "$2" "$3"
            ;;
        note)
            get_note_detail "$2"
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            show_help
            ;;
    esac
}

main "$@"
