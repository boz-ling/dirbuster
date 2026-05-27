# DirBuster - 多线程目录扫描器

一个用 Python 写的多线程 Web 目录扫描器，支持递归扫描、状态码筛选、结果导出。

## 功能

- ✅ 多线程并发扫描（ThreadPoolExecutor）
- ✅ 递归扫描（发现目录后自动深入）
- ✅ 自定义状态码筛选
- ✅ 结果导出为文本文件
- ✅ 自动补全 URL 协议头
- ✅ 详细的异常处理（超时、连接拒绝、SSL 错误）
- ✅ Ctrl+C 优雅中断
- ✅ 请求统计（成功/超时/错误）
- ✅ 自定义 User-Agent

## 快速开始

```bash
# 安装依赖
pip install requests

# 基本用法
python dirbuster.py -u http://example.com -w common.txt

# 常用选项
python dirbuster.py -u http://example.com -w common.txt -t 50 -s 200,403 -o result.txt

# 递归扫描（深度 2 层）
python dirbuster.py -u http://example.com -w common.txt -d 2
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-u` | 目标 URL | 必填 |
| `-w` | 字典文件路径 | 必填 |
| `-t` | 线程数 | 20 |
| `-o` | 输出文件路径 | 不输出 |
| `-s` | 筛选状态码 (如 `200,403`) | 200/301/302/401/403/500 |
| `-d` | 递归扫描深度 | 2 (0 = 不递归) |
| `--timeout` | 请求超时秒数 | 5 |
| `--no-banner` | 不显示启动画面 | 显示 |

## 示例

```bash
# 只显示 200 的页面
python dirbuster.py -u http://target.com -w common.txt -s 200

# 高并发扫描
python dirbuster.py -u http://target.com -w big.txt -t 100 -o results.txt

# 快速探测
python dirbuster.py -u http://target.com -w common.txt -t 50 -s 200,301,403 -d 0
```

## 输出格式

结果文件（如用 `-o` 指定）为制表符分隔的文本文件：

```
状态码    URL    大小(bytes)
--------------------------------------------------------------------------------
200    http://target.com/login.php    1342
403    http://target.com/config/      2208
301    http://target.com/admin        0
```

## 字典文件

`common.txt` 包含 351 条常见 Web 路径，适用于通用站点扫描。你也可以使用更大的字典（如 dirbuster 自带的 `directory-list-2.3-medium.txt`）。

## 环境要求

- Python 3.6+
- requests 库

```bash
pip install requests
```

## 免责声明

本工具仅用于授权测试和教育目的。使用者需遵守当地法律法规，未经授权扫描他人网站属于违法行为。
