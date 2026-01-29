#!/bin/bash
# 小红书自动互动脚本
# 使用方法：双击运行此脚本，或在终端执行

echo "🚀 启动小红书自动互动..."

# 检查 Firefox 是否运行
if ! pgrep -x "firefox" > /dev/null; then
    echo "📱 启动 Firefox..."
    firefox "https://www.xiaohongshu.com" &
    sleep 3
fi

echo "✅ 请在打开的 Firefox 中登录小红书（如果尚未登录）"
echo "📝 登录后，按 Enter 继续..."
read

echo "🔍 打开重庆 coser 搜索页面..."
firefox "https://www.xiaohongshu.com/search?keyword=重庆coser" &

echo "⏳ 等待页面加载..."
sleep 5

echo ""
echo "=================================================="
echo "💡 使用说明："
echo ""
echo "1. 在打开的页面中，按 F12 打开开发者工具"
echo "2. 切换到 Console（控制台）面板"
echo "3. 粘贴以下代码并按回车："
echo ""
echo "=================================================="

cat << 'JAVASCRIPT'
// 复制以下代码到浏览器控制台执行：

(async () => {
    console.log('🚀 开始自动互动...');
    
    // 配置
    const CONFIG = {
        like_probability: 0.8,      // 点赞概率 (80%)
        follow_probability: 0.5,    // 关注概率 (50%)
        comment_probability: 0.3,   // 评论概率 (30%)
        max_actions: 20,            // 最大操作数
        delay_min: 2000,            // 最小延迟 (毫秒)
        delay_max: 5000,            // 最大延迟 (毫秒)
    };
    
    function sleep(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }
    function randomDelay() { return sleep(Math.random() * (CONFIG.delay_max - CONFIG.delay_min) + CONFIG.delay_min); }
    
    // 评论模板
    const comments = [
        '太棒了！😍', '超级喜欢！💕', '绝了绝了！✨', 
        '美哭了好吗！😭', '这个质量绝了！👍', 'awsl！🔥',
        '太可了！💗', '神仙姐姐！🧚‍♀️', '太惊艳了吧！💫'
    ];
    
    function generateComment() {
        return comments[Math.floor(Math.random() * comments.length)];
    }
    
    // 查找并互动
    const notes = document.querySelectorAll('.note-item, .feed-item, .explore-card, [data-note-id]');
    console.log(`📝 发现 ${notes.length} 条笔记`);
    
    let liked = 0, followed = 0, commented = 0;
    
    for (let i = 0; i < Math.min(notes.length, CONFIG.max_actions); i++) {
        const note = notes[i];
        note.scrollIntoView({ behavior: 'smooth', block: 'center' });
        await randomDelay();
        
        const roll = Math.random();
        
        if (roll < CONFIG.like_probability) {
            // 点赞
            const likeBtn = note.querySelector('.like-btn, [data-component="like-btn"], .heart');
            if (likeBtn) {
                likeBtn.click();
                liked++;
            }
        } else if (roll < CONFIG.like_probability + CONFIG.follow_probability) {
            // 关注
            const followBtn = note.querySelector('.follow-btn, .btn-follow');
            if (followBtn && followBtn.textContent?.includes('关注')) {
                followBtn.click();
                followed++;
            }
        } else if (roll < CONFIG.like_probability + CONFIG.follow_probability + CONFIG.comment_probability) {
            // 评论
            const input = note.querySelector('textarea[placeholder*="评论"], input[placeholder*="评论"]');
            if (input) {
                input.focus();
                input.value = generateComment();
                input.dispatchEvent(new Event('input', { bubbles: true }));
                await sleep(500);
                const submit = note.querySelector('.comment-submit, .btn-comment');
                if (submit) submit.click();
                commented++;
            }
        }
        
        console.log(`  进度: ${i + 1}/${Math.min(notes.length, CONFIG.max_actions)}`);
        await randomDelay();
    }
    
    console.log('\\n🎉 完成！');
    console.log(`   点赞: ${liked} | 关注: ${followed} | 评论: ${commented}`);
})();
JAVASCRIPT

echo ""
echo "=================================================="
echo "4. 按 Enter 打开脚本文件位置..."
read
echo "📂 打开脚本目录..."
open /home/cz/clawd/canvas/ 2>/dev/null || xdg-open /home/cz/clawd/canvas/ 2>/dev/null || echo "请手动打开: /home/cz/clawd/canvas/"
