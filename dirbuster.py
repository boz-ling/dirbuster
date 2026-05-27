#!/usr/bin/env python3
"""
DirBuster - 多线程递归目录扫描器
Day 6: 异常处理加固 + README
"""

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import sys
import time
from urllib.parse import urljoin

BANNER = r"""
 ____  _  ____  _   _ ____  _____ ____  
|  _ \(_)/ ___|| | | | __ )| ____|  _ \ 
| | | | \___ \| | | |  _ \|  _| | |_) |
| |_| | |___) | |_| | |_) | |___|  _ < 
|____/|_|____/ \___/|____/|_____|_| \_\
"""

STATS = {"success": 0, "timeout": 0, "refused": 0, "error": 0}

def check_path(base_url, path, timeout_val):
    """检测单个路径，区分不同异常类型"""
    url = urljoin(base_url.rstrip("/") + "/", path)
    try:
        r = requests.get(url, timeout=timeout_val, allow_redirects=False, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        STATS["success"] += 1
        return (r.status_code, url, len(r.content))
    except requests.exceptions.ConnectTimeout:
        STATS["timeout"] += 1
    except requests.exceptions.ReadTimeout:
        STATS["timeout"] += 1
    except requests.exceptions.ConnectionError as e:
        if "refused" in str(e).lower():
            STATS["refused"] += 1
        else:
            STATS["error"] += 1
    except requests.exceptions.SSLError:
        STATS["error"] += 1
    except requests.exceptions.TooManyRedirects:
        STATS["error"] += 1
    except requests.exceptions.RequestException:
        STATS["error"] += 1
    return None

def is_directory(code, path):
    """判断路径是不是目录"""
    file_extensions = {".php", ".html", ".htm", ".asp", ".aspx", ".jsp",
                       ".txt", ".xml", ".json", ".md", ".yml", ".yaml",
                       ".ini", ".conf", ".lock", ".log", ".bak", ".zip",
                       ".tar", ".gz", ".sql", ".sh", ".bat", ".py",
                       ".htaccess", ".htpasswd", ".env", ".gitignore",
                       ".dockerfile"}
    for ext in file_extensions:
        if path.lower().endswith(ext):
            return False
    if code == 403:
        return True
    if code == 200 and path.endswith("/"):
        return True
    return False

def load_wordlist(filename):
    with open(filename, "r", encoding="utf-8", errors="ignore") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]

def save_results(results, filename):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("状态码\tURL\t大小(bytes)\n")
        f.write("-" * 80 + "\n")
        for code, url, size in results:
            f.write(f"{code}\t{url}\t{size}\n")
    print(f"[*] 结果已保存到: {filename}")

def scan_target(base_url, paths, filter_codes, threads, depth, max_depth,
                found_all, scanned_urls, timeout_val):
    """扫描一个目标"""
    dirs_here = []
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(check_path, base_url, path, timeout_val): path
                   for path in paths}
        for future in as_completed(futures):
            result = future.result()
            if not result:
                continue
            code, url, size = result
            if url in scanned_urls:
                continue
            scanned_urls.add(url)
            if code in filter_codes:
                size_str = f"({size} bytes)" if size < 1024 else f"({size//1024} KB)"
                indent = "  " * (max_depth - depth)
                print(f"{indent}[{code}] {url} {size_str}")
                found_all.append(result)
            path = futures[future]
            if depth > 0 and is_directory(code, path):
                dirs_here.append(url)
    return dirs_here

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="DirBuster - 多线程递归目录扫描器",
        epilog="示例: python dirbuster.py -u http://example.com -w common.txt -t 50 -o result.txt"
    )
    parser.add_argument("-u", "--url", required=True, help="目标URL")
    parser.add_argument("-w", "--wordlist", required=True, help="字典文件路径")
    parser.add_argument("-t", "--threads", type=int, default=20,
                        help="线程数 (默认: 20, 建议 10-100)")
    parser.add_argument("-o", "--output", help="输出文件路径")
    parser.add_argument("-s", "--status",
                        help="筛选状态码，逗号分隔 如: 200,403 (默认显示 200/301/302/401/403/500)")
    parser.add_argument("-d", "--depth", type=int, default=2,
                        help="递归深度 (默认: 2, 设为 0 不递归)")
    parser.add_argument("--timeout", type=int, default=5,
                        help="请求超时秒数 (默认: 5)")
    parser.add_argument("--no-banner", action="store_true", help="不显示Banner")
    args = parser.parse_args()

    # 状态码筛选
    if args.status:
        filter_codes = set(int(c.strip()) for c in args.status.split(","))
    else:
        filter_codes = {200, 301, 302, 303, 307, 308, 401, 403, 500}

    if not args.no_banner:
        print(BANNER)

    # 加载字典
    try:
        paths = load_wordlist(args.wordlist)
    except FileNotFoundError:
        print(f"[!] 错误: 找不到字典文件 '{args.wordlist}'")
        print(f"[!] 请确认文件路径是否正确")
        sys.exit(1)
    except Exception as e:
        print(f"[!] 读取字典文件失败: {e}")
        sys.exit(1)

    # 验证 URL
    if not args.url.startswith(("http://", "https://")):
        print(f"[!] 警告: URL 可能缺少协议头，已自动补全")
        args.url = "http://" + args.url

    print(f"[*] 目标: {args.url}")
    print(f"[*] 字典: {args.wordlist} ({len(paths)} 条)")
    print(f"[*] 线程: {args.threads}")
    print(f"[*] 超时: {args.timeout}s")
    print(f"[*] 筛选: {sorted(filter_codes)}")
    print(f"[*] 递归深度: {args.depth}")
    if args.output:
        print(f"[*] 输出: {args.output}")
    print("-" * 60)

    found_all = []
    scanned_urls = set()
    queue = [(args.url.rstrip("/"), args.depth)]
    start_time = time.time()

    # 优雅处理 Ctrl+C
    try:
        while queue:
            current_url, depth = queue.pop(0)
            if depth < 0:
                continue
            print(f"\n[*] 扫描: {current_url} (剩余递归深度: {depth})")
            dirs = scan_target(current_url, paths, filter_codes, args.threads,
                              depth, args.depth, found_all, scanned_urls,
                              args.timeout)
            for d in dirs:
                queue.append((d, depth - 1))
                print(f"  [+] 发现目录，加入递归: {d}")
    except KeyboardInterrupt:
        print("\n\n[!] 用户中断扫描，正在输出已发现的结果...")

    elapsed = time.time() - start_time
    print("\n" + "=" * 60)
    print(f"[*] 扫描结束! 耗时: {elapsed:.1f}s")
    print(f"[*] 成功请求: {STATS['success']}")
    if STATS["timeout"]:
        print(f"[*] 超时: {STATS['timeout']}")
    if STATS["refused"]:
        print(f"[*] 连接拒绝: {STATS['refused']}")
    if STATS["error"]:
        print(f"[*] 其他错误: {STATS['error']}")
    print(f"[*] 发现路径: {len(found_all)} 个")

    if found_all:
        print(f"\n[*] 按状态码分组:")
        for code in sorted(set(c for c, _, _ in found_all)):
            count = sum(1 for c2, _, _ in found_all if c2 == code)
            pages = [url for c2, url, _ in found_all if c2 == code]
            print(f"\n  [{code}] x {count}")
            for url in pages[:8]:
                print(f"    {url}")
            if len(pages) > 8:
                print(f"    ... 还有 {len(pages)-8} 个")
    else:
        print("\n[!] 未发现任何匹配的路径。可能原因:")
        print("    1. 目标网站无法访问 (检查 URL)")
        print("    2. 字典中没有匹配的路径")
        print("    3. 所有请求被拦截/重定向")

    if args.output:
        save_results(found_all, args.output)
