/**
 * 小红书自动化 - 简化版 (调试优化)
 * 
 * 使用方法：
 * 1. 在浏览器中打开小红书并登录
 * 2. 按 F12 打开开发者工具
 * 3. 切换到 Console 面板
 * 4. 复制下面的代码并按回车执行
 */

// ==================== 配置 ====================
const CONFIG = {
    like_probability: 0.8,      // 点赞概率
    follow_probability: 0.5,    // 关注概率
    comment_probability: 0.3,   // 评论概率
    max_actions: 20,            // 最大操作数
    delay_min: 2000,            // 最小延迟 (毫秒)
    delay_max: 5000             // 最大延迟 (毫秒)
};

// ==================== 工具函数 ====================
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
function randomDelay() { return sleep(Math.random() * (CONFIG.delay_max - CONFIG.delay_min) + CONFIG.delay_min); }
function randomItem(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

function generateComment() {
    return randomItem([
        '太棒了！', '超级喜欢！', '绝了！', '太可了！',
        'awsl！', '神仙姐姐！', '太惊艳了！', '绝绝子！'
    ]);
}

// ==================== 查找函数 ====================
function findNotes() {
    // 小红书的笔记元素可能有多种选择器
    const selectors = [
        '.feeds-container .note-item',           // 瀑布流
        '.feeds-list .note-item',                // 列表
        '.home-page .note-item',                 // 首页
        '.explore-feeds .note-item',             // 发现页
        '[class*="note"][class*="item"]',        // 包含 note 和 item 的类
        '.li-note-item',                         // 旧版选择器
        '.note-content',                         // 笔记内容
        '[data-note-id]',                        // 有 note-id 的元素
        '.card-wrap',                            // 卡片式布局
        '.feed-item',                            // 动态列表
        '.feeds-item',                           // 另一种动态
        'article.feed-item',                     // article 标签
        '.xhs-feed-container .note-item',        // 新版容器
    ];

    // 尝试所有选择器
    for (const sel of selectors) {
        const elements = document.querySelectorAll(sel);
        if (elements.length > 0) {
            // 过滤掉太小的元素（可能是误判）
            const validNotes = Array.from(elements).filter(el => {
                const rect = el.getBoundingClientRect();
                return rect.width > 100 && rect.height > 100;
            });
            if (validNotes.length > 0) {
                return { elements: validNotes, selector: sel };
            }
        }
    }

    // 兜底：查找所有可能包含笔记的容器
    const allArticles = document.querySelectorAll('article');
    if (allArticles.length > 0) {
        return { elements: Array.from(allArticles), selector: 'article' };
    }

    return { elements: [], selector: 'none' };
}

// ==================== 查找按钮 ====================
function findLikeButton(note) {
    // 点赞按钮的常见选择器
    const selectors = [
        '.like-btn',                             // 点赞按钮类
        '[data-component="like-btn"]',           // 组件式
        '.heart',                                // 心形图标
        '[aria-label*="赞"]',                    // 无障碍标签
        '[aria-label*="like"]',                  // 英文 like
        '.interaction-btn:nth-child(1)',         // 第一个交互按钮
        '.footer-actions .like',                 // 底部操作栏
        '.operate-btn.like',                     // 操作按钮
        '.post-actions .like-btn',               // 帖子操作栏
        '[class*="like"]',                       // 类名包含 like
    ];

    for (const sel of selectors) {
        const btn = note.querySelector(sel);
        if (btn) {
            // 检查是否已点赞（填充红色或粉色）
            const svg = btn.querySelector('svg');
            if (svg) {
                const fill = svg.getAttribute('fill') || '';
                const style = svg.getAttribute('style') || '';
                if (!fill.includes('currentColor') && !fill.includes('#fe2c55') && !fill.includes('red') && !style.includes('fill:')) {
                    return btn;
                }
            } else if (!btn.classList.contains('liked') && !btn.classList.contains('active')) {
                return btn;
            }
        }
    }
    return null;
}

function findFollowButton(note) {
    const selectors = [
        '.follow-btn',                           // 关注按钮
        '.btn-follow',                           // 按钮式
        '[data-action="follow"]',                // 动作式
        'button:contains("关注")',               // 文本包含（需 jQuery）
        '[class*="follow"]',                     // 类名包含
        '.user-info .follow',                    // 用户信息区
    ];

    for (const sel of selectors) {
        const btn = note.querySelector(sel);
        if (btn) {
            const text = btn.textContent?.trim() || '';
            if (text === '关注' || text === '+ 关注' || text === '关注她' || text === 'Follow') {
                if (!btn.classList.contains('following') && !btn.classList.contains('followed')) {
                    return btn;
                }
            }
        }
    }
    return null;
}

function findCommentElements(note) {
    // 查找评论输入框和发送按钮
    const input = note.querySelector('textarea, input[type="text"], [contenteditable="true"]');
    const submit = note.querySelector('.comment-submit, .btn-comment, [data-action="submit"], .send-btn, button[type="submit"]');
    return { input, submit };
}

// ==================== 主流程 ====================
async function runXiaohongshuAuto() {
    console.log('🚀 小红书自动化开始');
    console.log('📌 URL: ' + window.location.href);

    // 查找笔记
    const result = findNotes();
    const notes = result.elements;

    if (notes.length === 0) {
        console.log('❌ 未检测到笔记！');
        console.log('💡 提示：请确保：');
        console.log('   1. 页面已完全加载');
        console.log('   2. 向下滚动加载更多内容');
        console.log('   3. 尝试刷新页面后重试');
        console.log('   4. 检查页面是否在小红书站内');
        return { liked: 0, followed: 0, commented: 0 };
    }

    console.log('📊 检测到 ' + notes.length + ' 条笔记 (选择器: ' + result.selector + ')');
    console.log('📌 开始处理...\n');

    let liked = 0, followed = 0, commented = 0;

    for (let i = 0; i < Math.min(notes.length, CONFIG.max_actions); i++) {
        const note = notes[i];
        const index = i + 1;

        try {
            // 确保元素在视口中
            note.scrollIntoView({ behavior: 'smooth', block: 'center' });
            await randomDelay();

            // 随机选择操作
            const roll = Math.random();
            let action = null;

            if (roll < CONFIG.like_probability) action = 'like';
            else if (roll < CONFIG.like_probability + CONFIG.follow_probability) action = 'follow';
            else action = 'comment';

            let success = false;

            if (action === 'like') {
                const btn = findLikeButton(note);
                if (btn) {
                    btn.click();
                    success = true;
                    liked++;
                }
                console.log('👍 点赞 ' + index + '/' + Math.min(notes.length, CONFIG.max_actions) + ' ' + (success ? '✓' : '✗'));

            } else if (action === 'follow') {
                const btn = findFollowButton(note);
                if (btn) {
                    btn.click();
                    success = true;
                    followed++;
                }
                console.log('👥 关注 ' + index + '/' + Math.min(notes.length, CONFIG.max_actions) + ' ' + (success ? '✓' : '✗'));

            } else if (action === 'comment') {
                const { input, submit } = findCommentElements(note);
                if (input && submit) {
                    input.focus();
                    input.value = generateComment();
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    await sleep(500);
                    submit.click();
                    success = true;
                    commented++;
                }
                console.log('💬 评论 ' + index + '/' + Math.min(notes.length, CONFIG.max_actions) + ' ' + (success ? '✓' : '✗'));
            }

        } catch (e) {
            console.log('⚠️ 第 ' + index + ' 条异常: ' + e.message);
        }

        await sleep(800);
    }

    console.log('\n🎉 完成! 点赞:' + liked + ' 关注:' + followed + ' 评论:' + commented);
    return { liked, followed, commented };
}

// 立即执行
console.log('▶️ 复制完成，按回车开始执行...');
console.log('💡 如果没有反应，请手动输入: runXiaohongshuAuto()');
runXiaohongshuAuto();
