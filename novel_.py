# import os
# import time
# import requests
# from bs4 import BeautifulSoup

# BASE_URL = "https://www.xbiquge365.net"
# INDEX_URL = "https://www.xbiquge365.net/newbook/827261/"
# OUTPUT_FILE = "novel.txt"
# PROGRESS_FILE = "progress.txt"

# HEADERS = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
# }

# def get_chapter_list():
#     """抓取目录页，返回[(标题, 章节URL)]"""
#     resp = requests.get(INDEX_URL, headers=HEADERS, timeout=10)
#     resp.encoding = "utf-8"
#     soup = BeautifulSoup(resp.text, "html.parser")
    
#     chapter_links = []
#     # 目录在 id="list" 的 div 内
#     list_div = soup.find("ul", class_="info")
#     for a in list_div.find_all("a"):
#         title = a.get_text(strip=True)
#         href = a.get("href")
#         if not href.startswith("http"):
#             href = BASE_URL + href
#         chapter_links.append((title, href))
    
#     return chapter_links

# def get_last_progress():
#     """读取上次爬取的进度（章节索引）"""
#     if os.path.exists(PROGRESS_FILE):
#         with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
#             idx = f.read().strip()
#             return int(idx) if idx else 0
#     return 0

# def save_progress(idx):
#     """保存当前进度"""
#     with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
#         f.write(str(idx))

# def get_chapter_content(url):
#     """抓取章节正文"""
#     resp = requests.get(url, headers=HEADERS, timeout=10)
#     resp.encoding = "utf-8"
#     soup = BeautifulSoup(resp.text, "html.parser")
#     content_div = soup.find("div", id="txt")
#     # 处理多余的标签和空格
#     text = content_div.get_text("\n", strip=True)
#     return text

# def main():
#     chapters = get_chapter_list()
#     start_idx = get_last_progress()
#     print(f"总章节数: {len(chapters)}, 从第 {start_idx + 1} 章开始爬取...")

#     with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
#         for idx in range(start_idx, len(chapters)):
#             title, url = chapters[idx]
#             try:
#                 print(f"正在抓取第 {idx+1} 章: {title}")
#                 content = get_chapter_content(url)
#                 f.write(f"{title}\n{content}\n\n")
#                 f.flush()
#                 save_progress(idx + 1)
#                 time.sleep(0.5)  # 礼貌延迟，防止被封
#             except Exception as e:
#                 print(f"抓取失败: {title}, 错误: {e}")
#                 break

#     print("爬取完成！")

# if __name__ == "__main__":
#     main()


#######################################################################################################
# multithreading
import os
import time
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "https://www.xbiquge365.net"
INDEX_URL = "https://www.xbiquge365.net/newbook/827261/"
OUTPUT_FILE = "novel.txt"
PROGRESS_FILE = "progress.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def get_chapter_list():
    """抓取目录页，返回[(标题, 章节URL)]"""
    resp = requests.get(INDEX_URL, headers=HEADERS, timeout=10)
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")
    
    chapter_links = []
    # 目录在 id="list" 的 div 内
    list_div = soup.find("ul", class_="info")
    for a in list_div.find_all("a"):
        title = a.get_text(strip=True)
        href = a.get("href")
        if not href.startswith("http"):
            href = BASE_URL + href
        chapter_links.append((title, href))
    
    return chapter_links

def get_last_progress():
    """读取上次爬取的进度（章节索引）"""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            idx = f.read().strip()
            return int(idx) if idx else 0
    return 0

def save_progress(idx):
    """保存当前进度"""
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        f.write(str(idx))

def get_chapter_content(title, url):
    """抓取章节正文"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")
        content_div = soup.find("div", id="txt")
        # 处理多余的标签和空格
        text = content_div.get_text("\n", strip=True)
        return title, text
    except Exception as e:
        print(f"抓取失败: {title}, 错误: {e}")
        return title, None

def main():
    chapters = get_chapter_list()
    start_idx = get_last_progress()
    print(f"总章节数: {len(chapters)}, 从第 {start_idx + 1} 章开始爬取...")

    results = []  # 用于存储抓取结果

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {
            executor.submit(get_chapter_content, title, url): (idx, title)
            for idx, (title, url) in enumerate(chapters[start_idx:], start=start_idx)
        }

        for future in as_completed(futures):
            idx, title = futures[future]
            try:
                title, content = future.result()
                if content:
                    print(f"成功抓取第 {idx+1} 章: {title}")
                    results.append((idx, title, content))  # 保存章节索引、标题和内容
                    save_progress(idx + 1)
                else:
                    print(f"跳过第 {idx+1} 章: {title}")
            except Exception as e:
                print(f"处理失败: {title}, 错误: {e}")

    # 按章节索引排序
    results.sort(key=lambda x: x[0])

    # 写入文件
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        for idx, title, content in results:
            f.write(f"{title}\n{content}\n\n")
            f.flush()

    print("爬取完成！")

if __name__ == "__main__":
    main()