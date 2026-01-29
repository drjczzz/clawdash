/**
 * 小红书自动化 - 浏览器控制台脚本
 * 
 * 使用方法：
 * 1. 在 Firefox 中打开小红书并登录
 * 2. 按 F12 打开开发者工具
 * 3. 切换到 Console 面板
 * 4. 粘贴此脚本并按回车执行
 * 
 * 功能：
 * - 自动点赞笔记
 * - 自动关注作者
 * - 自动评论（参考现有评论）
 */

// ==================== 配置 ====================
const CONFIG = {
    like_probability: 0.8,      // 点赞概率 (80%)
    follow_probability: 0.5,    // 关注概率 (50%)
    comment_probability: 0.3,   // 评论概率 (30%)
    max_actions: 20,            // 最大操作数
    delay_min: 2000,            // 最小延迟 (毫秒)
    delay_max: 5000,            // 最大延迟 (毫秒)
    keywords: ['重庆', 'coser', 'cosplay', '二次元', '动漫'],  // 搜索关键词
    comment_templates: [
        '太棒了！😍',
        '超级喜欢！💕',
        '绝了绝了！✨',
        '美哭了好吗！😭',
        '这个质量绝了！👍',
        'awsl！🔥',
        '太可了！💗',
        '神仙姐姐！🧚‍♀️',
        '太惊艳了吧！💫',
        'awsl！跪了！🙏'
    ]
};

// ==================== 工具函数 ====================
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function randomDelay() {
    const ms = Math.random() * (CONFIG.delay_max - CONFIG.delay_min) + CONFIG.delay_min;
    return sleep(ms);
}

function randomItem(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
}

function generateComment(existingComments = []) {
    if (existingComments.length > 0 && Math.random() < 0.5) {
        // 基于现有评论生成
        const ref = randomItem(existingComments);
        const templates = [
            `借鉴了${ref.substring(0, 2)}，但${ref}更${ref.slice(-1)}！`,
            `和${ref}一样优秀！💯`,
            `${ref}太绝了！`,
        ];
        return randomItem(templates);
    }
    return randomItem(CONFIG.comment_templates);
}

// ==================== 核心功能 ====================

// 等待元素出现
async function waitForSelector(selector, timeout = 5000) {
    const startTime = Date.now();
    while (Date.now() - startTime < timeout) {
        const el = document.querySelector(selector);
        if (el) return el;
        await sleep(100);
    }
    return null;
}

// 点赞
async function likeNote(noteElement) {
    try {
        // 查找点赞按钮 - 小红书的点赞按钮通常是心形图标
        const likeBtn = noteElement.querySelector('.like-btn, [data-component="like-btn"], .heart, [aria-label*="赞"]');
        
        if (likeBtn && !likeBtn.classList.contains('active') && !likeBtn.classList.contains('liked')) {
            // 检查是否已经点赞
            const svg = likeBtn.querySelector('svg');
            if (svg && !svg.getAttribute('fill')?.includes('currentColor')) {
                likeBtn.click();
                console.log('👍 点赞成功');
                return true;
            }
        }
        return false;
    } catch (e) {
        console.log('⚠️ 点赞失败:', e.message);
        return false;
    }
}

// 关注
async function followAuthor(noteElement) {
    try {
        // 查找关注按钮
        const followBtn = noteElement.querySelector('.follow-btn, .btn-follow, [data-action="follow"], button:contains("关注")');
        
        if (followBtn && !followBtn.classList.contains('following')) {
            const text = followBtn.textContent?.trim();
            if (text === '关注' || text === '+ 关注') {
                followBtn.click();
                console.log('👥 关注成功');
                return true;
            }
        }
        return false;
    } catch (e) {
        console.log('⚠️ 关注失败:', e.message);
        return false;
    }
}

// 评论
async function commentNote(noteElement) {
    try {
        // 查找评论输入框
        const commentInput = noteElement.querySelector('textarea[placeholder*="评论"], input[placeholder*="评论"], .comment-input');
        
        if (commentInput) {
            // 获取现有评论
            const existingComments = [];
            const commentEls = noteElement.querySelectorAll('.comment-content, .comment-text');
            commentEls.forEach(el => existingComments.push(el.textContent));
            
            const comment = generateComment(existingComments);
            commentInput.focus();
            commentInput.value = comment;
            
            // 触发输入事件
            commentInput.dispatchEvent(new Event('input', { bubbles: true }));
            await sleep(500);
            
            // 查找发送按钮
            const submitBtn = noteElement.querySelector('.comment-submit, .btn-comment, [data-action="submit"]');
            if (submitBtn) {
                submitBtn.click();
                console.log('💬 评论成功:', comment);
                return true;
            }
        }
        return false;
    } catch (e) {
        console.log('⚠️ 评论失败:', e.message);
        return false;
    }
}

// ==================== 搜索和浏览 ====================

// 搜索重庆 coser
async function searchChongqingCoser() {
    console.log('\n🔍 搜索重庆 coser...');
    
    // 访问搜索页面
    const searchUrl = `https://www.xiaohongshu.com/search?keyword=${encodeURIComponent(randomItem(CONFIG.keywords))}`;
    window.open(searchUrl, '_blank');
    
    await sleep(3000);
    console.log('✅ 已打开搜索页面');
}

// 滚动加载更多
async function scrollAndLoad() {
    console.log('📜 滚动加载更多...');
    
    for (let i = 0; i < 5; i++) {
        window.scrollTo(0, document.body.scrollHeight);
        await sleep(2000);
    }
    
    console.log('✅ 滚动完成');
}

// ==================== 主流程 ====================

async function runAutomation() {
    console.log('🚀 小红书自动化启动！');
    console.log('📋 配置:', JSON.stringify(CONFIG, null, 2));
    
    let totalLikes = 0;
    let totalFollows = 0;
    let totalComments = 0;
    
    // 收集所有笔记元素
    const notes = document.querySelectorAll('.note-item, .feed-item, .explore-card, [data-note-id]');
    console.log(`\n📝 发现 ${notes.length} 条笔记`);
    
    // 随机选择笔记进行互动
    const selectedNotes = Array.from(notes).sort(() => Math.random() - 0.5).slice(0, CONFIG.max_actions);
    
    for (let i = 0; i < selectedNotes.length; i++) {
        const note = selectedNotes[i];
        
        try {
            // 确保元素可见
            note.scrollIntoView({ behavior: 'smooth', block: 'center' });
            await sleep(1000);
            
            // 随机执行操作
            const roll = Math.random();
            
            if (roll < CONFIG.like_probability) {
                if (await likeNote(note)) {
                    totalLikes++;
                }
            } else if (roll < CONFIG.like_probability + CONFIG.follow_probability) {
                if (await followAuthor(note)) {
                    totalFollows++;
                }
            } else if (roll < CONFIG.like_probability + CONFIG.follow_probability + CONFIG.comment_probability) {
                if (await commentNote(note)) {
                    totalComments++;
                }
            }
            
            // 随机延迟
            await randomDelay();
            
            console.log(`  进度: ${i + 1}/${selectedNotes.length}`);
            
        } catch (e) {
            console.log(`  ⚠️ 处理第 ${i + 1} 条时出错:`, e.message);
        }
    }
    
    console.log('\n🎉 自动化完成！');
    console.log(`   点赞: ${totalLikes}`);
    console.log(`   关注: ${totalFollows}`);
    console.log(`   评论: ${totalComments}`);
    
    return { totalLikes, totalFollows, totalComments };
}

// ==================== 便捷命令 ====================

console.log(`
╔═══════════════════════════════════════════════════╗
║     小红书自动化控制台脚本 - 已加载！              ║
╠═══════════════════════════════════════════════════╣
║  使用方法:                                         ║
║                                                   ║
║  runAutomation()    - 对当前页面自动互动          ║
║  searchCoser()      - 搜索重庆 coser 并打开新窗口  ║
║  scrollMore()       - 滚动加载更多                 ║
║                                                   ║
║  示例:                                            ║
║  > runAutomation()                          ║
║  > searchCoser()                            ║
╚═══════════════════════════════════════════════════╝
`);

// 导出便捷函数
window.searchCoser = searchChongqingCoser;
window.scrollMore = scrollAndLoad;
window.runAutomation = runAutomation;
