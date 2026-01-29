#!/usr/bin/env python3
"""
小红书自动化助手 - Python 版本
功能：
1. 读取 Firefox Cookies 自动登录
2. 自动关注重庆地区 coser 博主
3. 自动点赞笔记
4. 偶尔自动评论（参考前几条评论，微修改）
"""

import json
import os
import sqlite3
import time
import random
import sys

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("⚠️ requests 未安装，请运行: pip install requests")

# Firefox Profile 路径
FIREFOX_PROFILE = "/home/cz/snap/firefox/common/.mozilla/firefox/9dgo4do1.default"
COOKIES_DB = os.path.join(FIREFOX_PROFILE, "cookies.sqlite")

# 小红书 API 地址
XIAOHONGSHU_BASE = "https://www.xiaohongshu.com"

class XiaohongshuAuto:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": "https://www.xiaohongshu.com/",
        })
        self.cookies = []
    
    def read_cookies(self):
        """从 Firefox 读取小红书 Cookies"""
        print(f"📖 读取 Cookies: {COOKIES_DB}")
        
        if not os.path.exists(COOKIES_DB):
            print(f"❌ Cookie 文件不存在")
            return False
        
        try:
            # 复制数据库文件（因为 Firefox 运行时会被锁定）
            import shutil
            temp_db = "/tmp/xiaohongshu_cookies_copy.sqlite"
            shutil.copy2(COOKIES_DB, temp_db)
            
            # 同时复制 wal 文件
            wal_file = COOKIES_DB + "-wal"
            if os.path.exists(wal_file):
                shutil.copy2(wal_file, temp_db + "-wal")
            
            # 使用只读模式打开复制品
            conn = sqlite3.connect(f"file:{temp_db}?mode=ro", uri=True)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name, value, host, path, expiry
                FROM moz_cookies
                WHERE host LIKE '%xiaohongshu%' OR host LIKE '.xiaohongshu%'
            """)
            
            self.cookies = []
            for row in cursor.fetchall():
                self.cookies.append({
                    'name': row[0],
                    'value': row[1],
                    'domain': row[2],
                    'path': row[3] or '/',
                    'expires': row[4]
                })
            
            conn.close()
            
            # 将 cookies 添加到 session
            for cookie in self.cookies:
                self.session.cookies.set(cookie['name'], cookie['value'], domain=cookie['domain'])
            
            print(f"✅ 找到 {len(self.cookies)} 个 Cookies")
            return len(self.cookies) > 0
            
        except Exception as e:
            print(f"❌ 读取 Cookies 失败: {e}")
            return False
    
    def check_login(self):
        """检查登录状态"""
        print("\n🔐 检查登录状态...")
        
        try:
            response = self.session.get(
                f"{XIAOHONGSHU_BASE}/api/web/user/profile",
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success') and data.get('data', {}).get('user_id'):
                user_info = data['data']
                print(f"✅ 已登录！用户: {user_info.get('nickname', '未知')}")
                print(f"   粉丝: {user_info.get('followers', 0)} | 关注: {user_info.get('following', 0)}")
                return True
            else:
                print("❌ 未登录或 Cookie 已过期")
                return False
                
        except Exception as e:
            print(f"❌ 检查失败: {e}")
            return False
    
    def search_chongqing_coser(self):
        """搜索重庆 coser"""
        print("\n🔍 搜索重庆 coser...")
        
        try:
            response = self.session.get(
                f"{XIAOHONGSHU_BASE}/api/web/search/suggest",
                params={"keyword": "重庆coser"},
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                notes = data.get('data', {}).get('notes', [])
                print(f"✅ 找到 {len(notes)} 条相关笔记")
                
                for i, note in enumerate(notes[:5], 1):
                    print(f"  {i}. {note.get('title', '无标题')}")
                    print(f"     作者: {note.get('user', {}).get('nickname', '未知')}")
                    print(f"     点赞: {note.get('liked_count', 0)}")
                
                return notes
            else:
                print("❌ 搜索失败")
                return []
                
        except Exception as e:
            print(f"❌ 搜索出错: {e}")
            return []
    
    def get_feed(self):
        """获取关注动态"""
        print("\n📰 获取关注动态...")
        
        try:
            response = self.session.get(
                f"{XIAOHONGSHU_BASE}/api/web/feed",
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                notes = data.get('data', {}).get('notes', [])
                print(f"✅ 获取 {len(notes)} 条动态")
                return notes
            else:
                print("❌ 获取动态失败")
                return []
                
        except Exception as e:
            print(f"❌ 获取动态出错: {e}")
            return []
    
    def get_note_detail(self, note_id):
        """获取笔记详情"""
        print(f"\n📝 获取笔记详情: {note_id}")
        
        try:
            response = self.session.get(
                f"{XIAOHONGSHU_BASE}/api/web/note/detail",
                params={"note_id": note_id},
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                note = data.get('data', {})
                print(f"标题: {note.get('title', '无标题')}")
                print(f"作者: {note.get('user', {}).get('nickname', '未知')}")
                print(f"点赞: {note.get('liked_count', 0)}")
                print(f"评论: {note.get('comment_count', 0)}")
                return note
            else:
                print("❌ 获取笔记失败")
                return None
                
        except Exception as e:
            print(f"❌ 获取笔记出错: {e}")
            return None
    
    def like_note(self, note_id):
        """点赞笔记"""
        print(f"👍 点赞笔记: {note_id}")
        
        try:
            response = self.session.post(
                f"{XIAOHONGSHU_BASE}/api/web/interaction/like",
                json={"note_id": note_id, "type": "like"},
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                print("✅ 点赞成功")
                return True
            else:
                print(f"❌ 点赞失败: {data.get('msg', '未知错误')}")
                return False
                
        except Exception as e:
            print(f"❌ 点赞出错: {e}")
            return False
    
    def follow_user(self, user_id):
        """关注用户"""
        print(f"👥 关注用户: {user_id}")
        
        try:
            response = self.session.post(
                f"{XIAOHONGSHU_BASE}/api/web/user/follow",
                json={"user_id": user_id},
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                print("✅ 关注成功")
                return True
            else:
                print(f"❌ 关注失败: {data.get('msg', '未知错误')}")
                return False
                
        except Exception as e:
            print(f"❌ 关注出错: {e}")
            return False
    
    def generate_comment(self, existing_comments=None):
        """生成评论"""
        templates = [
            "太棒了！😍",
            "超级喜欢！💕",
            "绝了绝了！✨",
            "美哭了好吗！😭",
            "这个质量绝了！👍",
            "awsl！🔥",
            "太可了！💗",
            "神仙姐姐！🧚‍♀️",
            "太惊艳了吧！💫",
            "awsl！跪了！🙏"
        ]
        
        if existing_comments:
            # 基于现有评论生成类似的
            new_comments = []
            for i, ec in enumerate(existing_comments[:3]):
                if i % 2 == 0:
                    new_comments.append(f"借鉴了{ec[:3]}，但{ec}更{ec[-1]}！")
                else:
                    new_comments.append(f"和{ec}一样优秀！💯")
            templates.extend(new_comments)
        
        return random.choice(templates)
    
    def comment_note(self, note_id, content=None):
        """评论笔记"""
        print(f"💬 评论笔记: {note_id}")
        
        if not content:
            content = self.generate_comment()
        
        print(f"内容: {content}")
        
        try:
            response = self.session.post(
                f"{XIAOHONGSHU_BASE}/api/web/interaction/comment",
                json={"note_id": note_id, "content": content},
                timeout=10
            )
            
            data = response.json()
            
            if data.get('success'):
                print("✅ 评论成功")
                return True
            else:
                print(f"❌ 评论失败: {data.get('msg', '未知错误')}")
                return False
                
        except Exception as e:
            print(f"❌ 评论出错: {e}")
            return False
    
    def auto_interact(self, notes, like_prob=0.8, follow_prob=0.5, comment_prob=0.3):
        """自动互动"""
        print(f"\n✨ 开始自动互动 (目标: {len(notes)} 条笔记)")
        
        liked = 0
        followed = 0
        commented = 0
        
        for i, note in enumerate(notes, 1):
            try:
                note_id = note.get('note_id')
                user_id = note.get('user', {}).get('user_id')
                
                if not note_id:
                    continue
                
                # 点赞 (80% 概率)
                if random.random() < like_prob:
                    if self.like_note(note_id):
                        liked += 1
                    time.sleep(random.uniform(1, 3))
                
                # 关注 (50% 概率)
                if user_id and random.random() < follow_prob:
                    if self.follow_user(user_id):
                        followed += 1
                    time.sleep(random.uniform(2, 5))
                
                # 评论 (30% 概率)
                if random.random() < comment_prob:
                    if self.comment_note(note_id):
                        commented += 1
                    time.sleep(random.uniform(3, 6))
                
                print(f"  进度: {i}/{len(notes)}")
                
            except Exception as e:
                print(f"  ⚠️ 处理第{i}条时出错: {e}")
                continue
        
        print(f"\n🎉 互动完成！")
        print(f"   点赞: {liked} | 关注: {followed} | 评论: {commented}")
        
        return {'liked': liked, 'followed': followed, 'commented': commented}


def show_help():
    print("""
🚀 小红书自动化助手 - 使用方法

命令:
  check       - 检查登录状态
  search      - 搜索重庆 coser
  feed        - 获取关注动态
  like <id>   - 点赞笔记
  follow <id> - 关注用户
  comment <id> [内容] - 评论笔记
  note <id>   - 获取笔记详情
  auto        - 自动互动（点赞、关注、评论）
  help        - 显示帮助

示例:
  python3 xiaohongshu_auto.py check
  python3 xiaohongshu_auto.py search
  python3 xiaohongshu_auto.py auto

注意事项:
  - 需要先在 Firefox 登录小红书
  - Cookie 有效期有限，过期需要重新登录
  - 频繁操作可能触发风控
""")


def main():
    if not REQUESTS_AVAILABLE:
        print("❌ 请安装 requests: pip install requests")
        sys.exit(1)
    
    auto = XiaohongshuAuto()
    
    # 读取 cookies
    if not auto.read_cookies():
        print("❌ 无法读取 Cookies，请检查 Firefox 是否已登录小红书")
        sys.exit(1)
    
    # 根据命令执行操作
    command = sys.argv[1] if len(sys.argv) > 1 else 'help'
    
    if command == 'check':
        auto.check_login()
        
    elif command == 'search':
        auto.search_chongqing_coser()
        
    elif command == 'feed':
        notes = auto.get_feed()
        for i, note in enumerate(notes[:5], 1):
            print(f"{i}. {note.get('title', '无标题')} - {note.get('user', {}).get('nickname', '未知')}")
        
    elif command == 'like':
        if len(sys.argv) > 2:
            auto.like_note(sys.argv[2])
        else:
            print("用法: python3 xiaohongshu_auto.py like <note_id>")
        
    elif command == 'follow':
        if len(sys.argv) > 2:
            auto.follow_user(sys.argv[2])
        else:
            print("用法: python3 xiaohongshu_auto.py follow <user_id>")
        
    elif command == 'comment':
        if len(sys.argv) > 2:
            content = sys.argv[3] if len(sys.argv) > 3 else None
            auto.comment_note(sys.argv[2], content)
        else:
            print("用法: python3 xiaohongshu_auto.py comment <note_id> [内容]")
        
    elif command == 'note':
        if len(sys.argv) > 2:
            auto.get_note_detail(sys.argv[2])
        else:
            print("用法: python3 xiaohongshu_auto.py note <note_id>")
        
    elif command == 'auto':
        notes = auto.get_feed()
        if notes:
            auto.auto_interact(notes)
        else:
            print("❌ 无法获取动态")
        
    elif command in ['help', '--help', '-h']:
        show_help()
        
    else:
        show_help()


if __name__ == "__main__":
    main()
