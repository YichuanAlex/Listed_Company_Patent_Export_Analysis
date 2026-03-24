#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动化修复WebDriver版本不匹配问题
自动检测浏览器版本并下载对应驱动
"""

import os
import re
import subprocess
import urllib.request
import zipfile
import shutil
import tempfile
from typing import Optional, Tuple


def get_edge_version() -> Optional[str]:
    """获取Edge浏览器版本"""
    try:
        edge_path = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
        if os.path.exists(edge_path):
            result = subprocess.run([edge_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                # Microsoft Edge 134.0.3124.51 -> 134.0.3124.51
                match = re.search(r'(\d+\.\d+\.\d+\.\d+)', result.stdout)
                if match:
                    return match.group(1)
    except Exception as e:
        print(f"获取Edge版本失败: {e}")
    return None


def get_chrome_version() -> Optional[str]:
    """获取Chrome浏览器版本"""
    try:
        chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if os.path.exists(chrome_path):
            result = subprocess.run([chrome_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                # Google Chrome 145.0.7632.117 -> 145.0.7632.117
                match = re.search(r'(\d+\.\d+\.\d+\.\d+)', result.stdout)
                if match:
                    return match.group(1)
    except Exception as e:
        print(f"获取Chrome版本失败: {e}")
    return None


def download_file(url: str, dest_path: str) -> bool:
    """下载文件"""
    try:
        print(f"正在下载: {url}")
        print(f"保存到: {dest_path}")
        
        # 创建临时文件
        temp_file = dest_path + ".tmp"
        
        # 下载
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=60) as response:
            with open(temp_file, 'wb') as f:
                shutil.copyfileobj(response, f)
        
        # 移动到最终位置
        shutil.move(temp_file, dest_path)
        print(f"✓ 下载完成: {dest_path}")
        return True
        
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        if os.path.exists(temp_file):
            os.remove(temp_file)
        return False


def fix_edge_driver() -> bool:
    """修复Edge驱动"""
    print("=" * 60)
    print("修复Edge驱动")
    print("=" * 60)
    
    version = get_edge_version()
    if not version:
        print("✗ 无法获取Edge浏览器版本")
        return False
    
    print(f"Edge浏览器版本: {version}")
    major_version = version.split('.')[0]
    
    # 驱动保存路径
    driver_dir = "/Users/jiangzixi/Downloads/上市公司分析/scripts_专利数据/edgedriver_mac64"
    driver_path = os.path.join(driver_dir, "msedgedriver")
    
    # 备份旧驱动
    if os.path.exists(driver_path):
        backup_path = driver_path + ".backup"
        print(f"备份旧驱动到: {backup_path}")
        shutil.move(driver_path, backup_path)
    
    # 确保目录存在
    os.makedirs(driver_dir, exist_ok=True)
    
    # 下载URL（使用Microsoft官方CDN）
    download_url = f"https://msedgedriver.azureedge.net/{version}/edgedriver_mac64.zip"
    
    # 临时zip文件
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "edgedriver.zip")
    
    # 下载
    if not download_file(download_url, zip_path):
        # 尝试使用主版本号（可能小版本不完全匹配）
        print(f"尝试使用主版本 {major_version} 下载...")
        download_url = f"https://msedgedriver.azureedge.net/{major_version}.0.3124.51/edgedriver_mac64.zip"
        if not download_file(download_url, zip_path):
            print("✗ Edge驱动下载失败")
            return False
    
    # 解压
    try:
        print("解压驱动...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # 查找解压后的驱动
        extracted_driver = os.path.join(temp_dir, "msedgedriver")
        if not os.path.exists(extracted_driver):
            # 可能在子目录中
            for root, dirs, files in os.walk(temp_dir):
                if "msedgedriver" in files:
                    extracted_driver = os.path.join(root, "msedgedriver")
                    break
        
        # 移动到目标位置
        if os.path.exists(extracted_driver):
            shutil.move(extracted_driver, driver_path)
            os.chmod(driver_path, 0o755)
            print(f"✓ Edge驱动已安装: {driver_path}")
            
            # 验证
            result = subprocess.run([driver_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✓ 驱动版本: {result.stdout.strip()}")
                return True
        else:
            print("✗ 解压后找不到驱动文件")
            return False
            
    except Exception as e:
        print(f"✗ 解压失败: {e}")
        return False
    finally:
        # 清理临时文件
        shutil.rmtree(temp_dir, ignore_errors=True)
        if os.path.exists(zip_path):
            os.remove(zip_path)


def fix_chrome_driver() -> bool:
    """修复Chrome驱动"""
    print("=" * 60)
    print("修复Chrome驱动")
    print("=" * 60)
    
    version = get_chrome_version()
    if not version:
        print("✗ 无法获取Chrome浏览器版本")
        return False
    
    print(f"Chrome浏览器版本: {version}")
    major_version = version.split('.')[0]
    
    # 驱动保存路径
    driver_dir = "/Users/jiangzixi/Downloads/上市公司分析/scripts_专利数据/chromedriver_mac64"
    driver_path = os.path.join(driver_dir, "chromedriver")
    
    # 备份旧驱动
    if os.path.exists(driver_path):
        backup_path = driver_path + ".backup"
        print(f"备份旧驱动到: {backup_path}")
        shutil.move(driver_path, backup_path)
    
    # 确保目录存在
    os.makedirs(driver_dir, exist_ok=True)
    
    # Chrome for Testing 下载URL（Chrome 115+ 使用新地址）
    # 使用 Chrome for Testing 版本
    cft_url = f"https://storage.googleapis.com/chrome-for-testing-public/{version}/mac-arm64/chromedriver-mac-arm64.zip"
    
    # 临时zip文件
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "chromedriver.zip")
    
    # 下载
    if not download_file(cft_url, zip_path):
        # 尝试旧地址（114及以下）
        old_url = f"https://chromedriver.storage.googleapis.com/{version}/chromedriver_mac64.zip"
        print(f"尝试旧版下载地址...")
        if not download_file(old_url, zip_path):
            print("✗ Chrome驱动下载失败")
            return False
    
    # 解压
    try:
        print("解压驱动...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # 查找解压后的驱动（新版Chrome for Testing结构不同）
        extracted_driver = None
        for root, dirs, files in os.walk(temp_dir):
            if "chromedriver" in files or "chromedriver-mac-arm64" in files:
                for f in files:
                    if "chromedriver" in f and not f.endswith(".zip"):
                        extracted_driver = os.path.join(root, f)
                        break
        
        if extracted_driver and os.path.exists(extracted_driver):
            shutil.move(extracted_driver, driver_path)
            os.chmod(driver_path, 0o755)
            print(f"✓ Chrome驱动已安装: {driver_path}")
            
            # 验证
            result = subprocess.run([driver_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✓ 驱动版本: {result.stdout.strip()}")
                return True
        else:
            print("✗ 解压后找不到驱动文件")
            print(f"临时目录内容: {os.listdir(temp_dir)}")
            return False
            
    except Exception as e:
        print(f"✗ 解压失败: {e}")
        return False
    finally:
        # 清理临时文件
        shutil.rmtree(temp_dir, ignore_errors=True)
        if os.path.exists(zip_path):
            os.remove(zip_path)


def main():
    print("\n" + "=" * 60)
    print("WebDriver 自动修复工具")
    print("=" * 60)
    
    # 检测浏览器
    edge_ver = get_edge_version()
    chrome_ver = get_chrome_version()
    
    print(f"\n检测到:")
    if edge_ver:
        print(f"  ✓ Edge: {edge_ver}")
    else:
        print(f"  ✗ Edge: 未安装")
    
    if chrome_ver:
        print(f"  ✓ Chrome: {chrome_ver}")
    else:
        print(f"  ✗ Chrome: 未安装")
    
    # 选择修复哪个
    success = False
    
    if edge_ver:
        print(f"\n优先修复Edge驱动...")
        if fix_edge_driver():
            success = True
        else:
            print("Edge修复失败，尝试Chrome...")
            if chrome_ver and fix_chrome_driver():
                success = True
    
    elif chrome_ver:
        print(f"\n修复Chrome驱动...")
        success = fix_chrome_driver()
    
    else:
        print("✗ 未检测到任何支持的浏览器")
        return False
    
    print("\n" + "=" * 60)
    if success:
        print("✓ 驱动修复成功！可以运行爬虫脚本了")
        print("=" * 60)
        print("\n运行命令:")
        print("python patent.py")
        return True
    else:
        print("✗ 驱动修复失败")
        print("=" * 60)
        print("\n请手动下载:")
        if edge_ver:
            print(f"Edge: https://msedgedriver.azureedge.net/{edge_ver}/edgedriver_mac64.zip")
        if chrome_ver:
            print(f"Chrome: https://storage.googleapis.com/chrome-for-testing-public/{chrome_ver}/mac-arm64/chromedriver-mac-arm64.zip")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)