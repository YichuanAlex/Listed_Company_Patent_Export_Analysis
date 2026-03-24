#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上市公司专利数据爬虫脚本 - 百度搜索版（支持断点续传）
修复版：优化搜索策略，解决返回0结果问题
"""

import pandas as pd
import re
import time
import os
import json
import random
import subprocess
import tempfile
from typing import Dict, List, Set, Optional
from urllib.parse import quote
from datetime import datetime
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('patent_crawler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BaiduPatentCrawler:
    def __init__(self, checkpoint_dir: str = "checkpoints"):
        self.checkpoint_dir = checkpoint_dir
        self.progress_file = os.path.join(checkpoint_dir, "progress.json")
        self.results_file = os.path.join(checkpoint_dir, "results.parquet")
        
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        self.processed_ids: Set[int] = set()
        self.all_results: List[Dict] = []
        
        self.load_progress()
        
        self.driver = None
        self.browser_type = "edge"
        self.delay_min = 3  # 增加延迟
        self.delay_max = 6
        
        # 统计搜索成功次数
        self.search_stats = {'success': 0, 'captcha': 0, 'empty': 0, 'error': 0}
        
    def load_progress(self):
        """加载已处理进度"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    progress = json.load(f)
                    self.processed_ids = set(progress.get('processed_ids', []))
                    logger.info(f"已加载进度，发现 {len(self.processed_ids)} 个已处理ID")
            except Exception as e:
                logger.error(f"加载进度文件失败: {e}")
                self.processed_ids = set()
        
        if os.path.exists(self.results_file):
            try:
                df = pd.read_parquet(self.results_file)
                self.all_results = df.to_dict('records')
                logger.info(f"已加载 {len(self.all_results)} 条历史结果")
            except Exception as e:
                logger.error(f"加载结果文件失败: {e}")
                self.all_results = []
    
    def save_progress(self):
        """保存进度"""
        try:
            progress = {
                'processed_ids': sorted(list(self.processed_ids)),
                'last_update': datetime.now().isoformat(),
                'total_processed': len(self.processed_ids)
            }
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存进度失败: {e}")
    
    def save_results_immediate(self, new_records: List[Dict], company_id: int):
        """立即保存结果"""
        try:
            self.all_results.extend(new_records)
            df = pd.DataFrame(self.all_results)
            df.to_parquet(self.results_file, index=False)
            self.processed_ids.add(company_id)
            self.save_progress()
            logger.info(f"✓ ID {company_id} 已保存，共 {len(self.all_results)} 条记录")
        except Exception as e:
            logger.error(f"保存失败 ID {company_id}: {e}")
    
    def is_id_processed(self, company_id: int) -> bool:
        return company_id in self.processed_ids
    
    def get_edge_version(self) -> Optional[str]:
        try:
            edge_path = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
            if os.path.exists(edge_path):
                result = subprocess.run([edge_path, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return result.stdout.strip()
        except:
            pass
        return None
    
    def get_chrome_version(self) -> Optional[str]:
        try:
            chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
            if os.path.exists(chrome_path):
                result = subprocess.run([chrome_path, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return result.stdout.strip()
        except:
            pass
        return None
    
    def check_version_compatibility(self, driver_path: str, browser_type: str = "edge") -> bool:
        """简化版本检查"""
        try:
            result = subprocess.run([driver_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                driver_ver = result.stdout.strip()
                logger.info(f"驱动版本: {driver_ver}")
                return True
        except:
            pass
        return True
    
    def find_edge_driver(self) -> Optional[str]:
        """查找Edge驱动"""
        paths = [
            "/Users/jiangzixi/Downloads/上市公司分析/scripts_专利数据/edgedriver_mac64/msedgedriver",
            os.path.join(os.path.dirname(__file__), "edgedriver_mac64/msedgedriver"),
            "/usr/local/bin/msedgedriver",
        ]
        
        for path in paths:
            expanded = os.path.expanduser(path)
            if os.path.isfile(expanded):
                if self.check_version_compatibility(expanded, "edge"):
                    if os.access(expanded, os.X_OK):
                        return os.path.abspath(expanded)
                    try:
                        os.chmod(expanded, 0o755)
                        return os.path.abspath(expanded)
                    except:
                        pass
        return None
    
    def find_chrome_driver(self) -> Optional[str]:
        """查找Chrome驱动"""
        paths = [
            "/Users/jiangzixi/Downloads/上市公司分析/scripts_专利数据/chromedriver-mac-arm64/chromedriver",
            "/opt/homebrew/bin/chromedriver",
            "/usr/local/bin/chromedriver",
        ]
        
        for path in paths:
            expanded = os.path.expanduser(path)
            if os.path.isfile(expanded):
                if self.check_version_compatibility(expanded, "chrome"):
                    if os.access(expanded, os.X_OK):
                        logger.info(f"✓ 使用Chrome驱动: {expanded}")
                        return os.path.abspath(expanded)
                    try:
                        os.chmod(expanded, 0o755)
                        return os.path.abspath(expanded)
                    except:
                        pass
        return None
    
    def init_browser(self, driver_path: str = None, use_chrome: bool = False):
        """初始化浏览器"""
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            self.By = By
            self.WebDriverWait = WebDriverWait
            self.EC = EC
            
            if use_chrome:
                from selenium.webdriver.chrome.options import Options as ChromeOptions
                from selenium.webdriver.chrome.service import Service as ChromeService
                
                self.browser_type = "chrome"
                driver_path = driver_path or self.find_chrome_driver()
                
                if not driver_path:
                    logger.error("未找到Chrome驱动")
                    return False
                
                options = ChromeOptions()
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                options.add_argument('--remote-debugging-port=9222')
                options.add_argument('--remote-allow-origins=*')
                
                # 使用临时用户数据目录
                user_data_dir = tempfile.mkdtemp(prefix="chrome_profile_")
                options.add_argument(f'--user-data-dir={user_data_dir}')
                
                options.add_experimental_option('excludeSwitches', ['enable-automation'])
                options.add_experimental_option('useAutomationExtension', False)
                
                service = ChromeService(executable_path=driver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
                
            else:
                from selenium.webdriver.edge.options import Options as EdgeOptions
                from selenium.webdriver.edge.service import Service as EdgeService
                
                self.browser_type = "edge"
                driver_path = driver_path or self.find_edge_driver()
                
                if not driver_path:
                    return self.init_browser(use_chrome=True)
                
                options = EdgeOptions()
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                options.add_argument('--remote-debugging-port=9222')
                options.add_argument('--remote-allow-origins=*')
                options.add_argument('--disable-setuid-sandbox')
                
                user_data_dir = tempfile.mkdtemp(prefix="edge_profile_")
                options.add_argument(f'--user-data-dir={user_data_dir}')
                
                options.add_experimental_option('excludeSwitches', ['enable-automation'])
                options.add_experimental_option('useAutomationExtension', False)
                
                service = EdgeService(executable_path=driver_path)
                
                try:
                    self.driver = webdriver.Edge(service=service, options=options)
                except:
                    return self.init_browser(use_chrome=True)
            
            # 隐藏webdriver特征
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': 'Object.defineProperty(navigator, "webdriver", {get: () => undefined})'
            })
            
            self.driver.set_window_size(1920, 1080)
            logger.info(f"✓ {self.browser_type.capitalize()}浏览器初始化成功")
            
            # 先访问百度首页，建立会话
            logger.info("预热浏览器，访问百度首页...")
            self.driver.get("https://www.baidu.com")
            time.sleep(2)
            
            return True
            
        except Exception as e:
            logger.error(f"浏览器初始化失败: {e}")
            if not use_chrome:
                return self.init_browser(use_chrome=True)
            return False
    
    def close_browser(self):
        """关闭浏览器"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            # 打印统计
            total = sum(self.search_stats.values())
            if total > 0:
                logger.info(f"搜索统计: 成功{self.search_stats['success']}, "
                          f"验证码{self.search_stats['captcha']}, "
                          f"空结果{self.search_stats['empty']}, "
                          f"错误{self.search_stats['error']}")
        except:
            pass
    
    def random_delay(self):
        """随机延迟"""
        delay = random.uniform(self.delay_min, self.delay_max)
        time.sleep(delay)
    
    def search_baidu(self, query: str) -> str:
        """
        优化百度搜索策略
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 构建搜索URL - 使用更完整的参数
                encoded_query = quote(query)
                search_url = f"https://www.baidu.com/s?wd={encoded_query}&tn=baidu&cl=3&rn=100"
                
                logger.info(f"  搜索 [{attempt+1}/{max_retries}]: {query}")
                
                self.driver.get(search_url)
                
                # 等待页面加载 - 增加等待时间
                time.sleep(3)  # 固定等待3秒
                
                # 检查是否出现验证码
                page_source = self.driver.page_source
                
                if "验证码" in page_source or "security" in page_source.lower():
                    logger.warning("  ⚠️ 遇到验证码页面")
                    self.search_stats['captcha'] += 1
                    if attempt < max_retries - 1:
                        logger.info("  等待10秒后重试...")
                        time.sleep(10)
                        continue
                    return ""
                
                # 检查是否加载成功
                try:
                    wait = self.WebDriverWait(self.driver, 15)
                    # 等待多个可能的元素
                    wait.until(lambda driver: 
                        driver.find_element(self.By.ID, "content_left") or 
                        driver.find_element(self.By.CLASS_NAME, "result") or
                        driver.find_element(self.By.CLASS_NAME, "c-container")
                    )
                except:
                    logger.warning("  等待超时，但继续处理")
                
                self.random_delay()
                
                html = self.driver.page_source
                
                # 检查是否有结果
                if "百度为您找到相关结果" in html or "找到相关结果" in html:
                    self.search_stats['success'] += 1
                    return html
                elif "很抱歉" in html or "没有找到" in html:
                    logger.info("  百度返回: 没有找到相关结果")
                    self.search_stats['empty'] += 1
                    return html
                else:
                    # 可能页面还没完全加载
                    logger.warning("  页面内容异常，可能未完全加载")
                    if attempt == max_retries - 1:
                        return html
                    time.sleep(5)
                
            except Exception as e:
                logger.error(f"  搜索失败: {e}")
                self.search_stats['error'] += 1
                if attempt < max_retries - 1:
                    time.sleep(5)
        
        return ""
    
    def extract_patent_count(self, html: str, patent_type: str) -> int:
        """
        优化专利数量提取 - 多种策略
        """
        if not html:
            return 0
        
        count = 0
        found_patterns = []
        
        # 策略1: 百度标准结果格式
        patterns = [
            (r'百度为您找到相关结果约\s*([,\d]+)\s*个', '百度标准'),
            (r'找到相关结果约\s*([,\d]+)\s*个', '相关结果'),
            (r'约\s*([,\d]+)\s*个结果', '约X个结果'),
            (r'共?\s*找到\s*([,\d]+)\s*条结果', '共找到'),
            (r'检索到\s*([,\d]+)\s*件', '检索到'),
            (r'([,\d]+)\s*件专利', '件专利'),
            (r'([,\d]+)\s*条专利', '条专利'),
            (r'([,\d]+)\s*项专利', '项专利'),
            (r'([,\d]+)\s*条记录', '条记录'),
            (r'([,\d]+)\s*个', '个'),
        ]
        
        for pattern, name in patterns:
            matches = re.findall(pattern, html)
            for match in matches:
                try:
                    num_str = match.replace(',', '').replace(' ', '')
                    num = int(num_str)
                    if num > 0 and num > count:
                        count = num
                        found_patterns.append((name, num))
                except ValueError:
                    continue
        
        # 策略2: 针对专利搜索的特殊格式
        # 百度专利搜索有时会显示"发明( X ) 实用新型( Y ) 外观( Z )"
        patent_section_patterns = [
            rf'发明[专]?利?[（(]?\s*([,\d]+)\s*[)）]?',
            rf'实用新型[（(]?\s*([,\d]+)\s*[)）]?', 
            rf'外观[设计]?[专]?利?[（(]?\s*([,\d]+)\s*[)）]?',
        ]
        
        for pattern in patent_section_patterns:
            matches = re.findall(pattern, html)
            for match in matches:
                try:
                    num = int(match.replace(',', ''))
                    if num > count:
                        count = num
                        found_patterns.append(('专利分类', num))
                except:
                    pass
        
        # 策略3: 查找搜索结果中的数字（更宽松）
        # 有时数字在title或meta中
        loose_patterns = [
            r'"result_num":\s*"?([,\d]+)"?',
            r'num["\']?\s*[:=]\s*["\']?([,\d]+)',
        ]
        
        for pattern in loose_patterns:
            matches = re.findall(pattern, html)
            for match in matches:
                try:
                    num = int(match.replace(',', ''))
                    if num > count:
                        count = num
                        found_patterns.append(('JSON数据', num))
                except:
                    pass
        
        if found_patterns:
            logger.debug(f"  匹配到的模式: {found_patterns}")
        
        return count
    
    def get_company_year_patents(self, company_name: str, year: int) -> Dict[str, int]:
        """
        优化搜索查询构建
        """
        results = {
            'invention': 0,
            'utility_model': 0,
            'design': 0,
            'total': 0
        }
        
        # 清理公司名称
        clean_name = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', company_name)
        if not clean_name or len(clean_name) < 2:
            return results
        
        # 优化搜索查询 - 使用更精确的关键词
        searches = [
            ('invention', f'{clean_name} {year}年 发明专利 申请', '发明专利'),
            ('utility_model', f'{clean_name} {year}年 实用新型专利 申请', '实用新型'),
            ('design', f'{clean_name} {year}年 外观设计专利 申请', '外观设计'),
        ]
        
        for key, query, chinese_name in searches:
            try:
                html = self.search_baidu(query)
                
                # 保存调试HTML（前几次搜索）
                if self.search_stats['success'] <= 3:
                    debug_file = f"debug_search_{clean_name}_{year}_{key}.html"
                    try:
                        with open(debug_file, 'w', encoding='utf-8') as f:
                            f.write(html[:5000])  # 只保存前5000字符
                        logger.debug(f"  保存调试文件: {debug_file}")
                    except:
                        pass
                
                count = self.extract_patent_count(html, key)
                results[key] = count
                results['total'] += count
                
                status = "✓" if count > 0 else "○"
                logger.info(f"    {status} {year}年 {chinese_name}: {count}件")
                
                # 如果连续多次0结果，可能是被反爬了，增加延迟
                if count == 0 and self.search_stats['empty'] > 5:
                    logger.warning("  检测到可能触发反爬，增加延迟...")
                    time.sleep(10)
                
            except Exception as e:
                logger.error(f"    ✗ 搜索失败 {query}: {e}")
        
        return results
    
    def read_company_data(self, file_path: str) -> pd.DataFrame:
        """读取上市公司数据"""
        logger.info(f"正在读取文件: {file_path}")
        df = pd.read_excel(file_path)
        
        # 按id分组
        company_groups = df.groupby('id')['股票简称'].apply(
            lambda x: list(set(x.dropna().astype(str).tolist()))
        ).reset_index()
        company_groups.columns = ['id', 'company_names']
        
        logger.info(f"共读取 {len(company_groups)} 个唯一id")
        
        # 显示前几个公司示例
        sample = company_groups.head(3)
        for _, row in sample.iterrows():
            logger.info(f"  示例 ID {row['id']}: {row['company_names']}")
        
        return company_groups
    
    def process_single_company(self, company_id: int, company_names: List[str]) -> List[Dict]:
        """处理单个公司"""
        if self.is_id_processed(company_id):
            logger.info(f"跳过 ID {company_id}（已处理）")
            return []
        
        logger.info(f"\n开始处理 ID {company_id}: {company_names}")
        
        records = []
        
        # 优先使用第一个名称（通常是当前名称）
        for idx, company_name in enumerate(company_names):
            clean_name = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', company_name)
            if not clean_name or len(clean_name) < 2:
                continue
            
            # 如果是别名，标注一下
            name_type = "主名称" if idx == 0 else "历史名称"
            logger.info(f"  使用{name_type}: {company_name}")
            
            for year in range(2014, 2025):
                try:
                    patent_data = self.get_company_year_patents(clean_name, year)
                    
                    record = {
                        'id': company_id,
                        '股票简称': company_name,
                        '查询年份': year,
                        '发明专利数量': patent_data['invention'],
                        '实用新型专利数量': patent_data['utility_model'],
                        '外观设计专利数量': patent_data['design'],
                        '专利总数': patent_data['total'],
                        '查询时间': datetime.now().isoformat()
                    }
                    records.append(record)
                    
                    # 如果已经找到专利数据，其他年份可能也有，继续查询
                    # 如果连续3年都是0，可能是公司名称问题，尝试下一个名称
                    
                except Exception as e:
                    logger.error(f"  处理失败 {company_name} {year}: {e}")
                    records.append({
                        'id': company_id,
                        '股票简称': company_name,
                        '查询年份': year,
                        '发明专利数量': 0,
                        '实用新型专利数量': 0,
                        '外观设计专利数量': 0,
                        '专利总数': 0,
                        '查询时间': datetime.now().isoformat(),
                        '备注': f'查询失败: {str(e)}'
                    })
            
            # 如果第一个名称就找到了专利数据，不再尝试其他名称
            total_patents = sum(r['专利总数'] for r in records if r['股票简称'] == company_name)
            if total_patents > 0:
                logger.info(f"  ✓ 通过'{company_name}'找到 {total_patents} 件专利，跳过其他名称")
                break
        
        # 保存结果
        if records:
            self.save_results_immediate(records, company_id)
        
        return records
    
    def run(self, input_file: str, output_file: str = None, driver_path: str = None, use_chrome: bool = False):
        """主运行函数"""
        if output_file is None:
            output_file = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                'company_patents_2014_2024_final.xlsx'
            )
        
        # 检查已有结果
        if os.path.exists(output_file):
            logger.info(f"发现已存在的输出文件: {output_file}")
            try:
                existing_df = pd.read_excel(output_file)
                existing_ids = set(existing_df['id'].unique())
                logger.info(f"输出文件包含 {len(existing_ids)} 个ID的数据")
                self.processed_ids.update(existing_ids)
            except Exception as e:
                logger.error(f"读取已有输出文件失败: {e}")
        
        # 初始化浏览器
        if not self.init_browser(driver_path=driver_path, use_chrome=use_chrome):
            logger.error("浏览器初始化失败，退出")
            return None
        
        try:
            # 读取数据
            company_df = self.read_company_data(input_file)
            total = len(company_df)
            
            remaining = company_df[~company_df['id'].isin(self.processed_ids)]
            logger.info(f"\n总计 {total} 个ID，已处理 {len(self.processed_ids)} 个，剩余 {len(remaining)} 个")
            
            if len(remaining) == 0:
                logger.info("所有ID已处理完成！")
                return self.export_final_results(output_file)
            
            # 处理
            for idx, (_, row) in enumerate(remaining.iterrows(), 1):
                company_id = row['id']
                company_names = row['company_names']
                
                logger.info(f"\n{'='*60}")
                logger.info(f"进度: {idx}/{len(remaining)} ({idx/len(remaining)*100:.1f}%) | 总体: {len(self.processed_ids)+1}/{total}")
                logger.info(f"{'='*60}")
                
                self.process_single_company(company_id, company_names)
                
                # 每5个ID保存一次
                if idx % 5 == 0:
                    self.save_progress()
                    logger.info(f"--- 强制保存进度，已完成 {len(self.processed_ids)}/{total} ---")
                
                # 每50个ID暂停一下，防止被封
                if idx % 50 == 0:
                    logger.info("=== 处理50个公司，暂停30秒防止被封 ===")
                    time.sleep(30)
            
            return self.export_final_results(output_file)
            
        except KeyboardInterrupt:
            logger.warning("\n用户中断，保存进度...")
            self.save_progress()
            return None
            
        except Exception as e:
            logger.error(f"运行出错: {e}")
            self.save_progress()
            raise
            
        finally:
            self.close_browser()
    
    def export_final_results(self, output_file: str) -> pd.DataFrame:
        """导出最终结果"""
        if not self.all_results:
            logger.warning("没有数据可导出")
            return None
        
        df = pd.DataFrame(self.all_results)
        df = df.sort_values(['id', '查询年份', '股票简称'])
        
        df.to_excel(output_file, index=False, engine='openpyxl')
        logger.info(f"\n✓ 最终结果已保存到: {output_file}")
        
        # 统计
        summary = df.groupby('查询年份').agg({
            '发明专利数量': 'sum',
            '实用新型专利数量': 'sum',
            '外观设计专利数量': 'sum',
            '专利总数': 'sum'
        }).reset_index()
        
        print("\n" + "="*60)
        print("年度专利统计摘要:")
        print("="*60)
        print(summary.to_string(index=False))
        
        # 统计有专利的公司
        companies_with_patents = df[df['专利总数'] > 0]['id'].nunique()
        print(f"\n总计:")
        print(f"  - 处理公司数: {df['id'].nunique()}")
        print(f"  - 有专利的公司: {companies_with_patents}")
        print(f"  - 总记录数: {len(df)}")
        print(f"  - 总专利数: {df['专利总数'].sum()}")
        print("="*60)
        
        return df


def reset_progress(checkpoint_dir: str = "checkpoints"):
    """重置进度"""
    import shutil
    if os.path.exists(checkpoint_dir):
        shutil.rmtree(checkpoint_dir)
        logger.info(f"已清除检查点目录: {checkpoint_dir}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='上市公司专利爬虫')
    parser.add_argument('--input', '-i', 
                       default="/Users/jiangzixi/Downloads/上市公司分析/上市公司常用控制变量2000-2024（未剔除未缩尾）/上市公司常用控制变量2000-2024（未剔除未缩尾）.xlsx",
                       help='输入Excel文件路径')
    parser.add_argument('--output', '-o', 
                       default="company_patents_2014_2024_final.xlsx",
                       help='输出Excel文件路径')
    parser.add_argument('--reset', '-r', 
                       action='store_true',
                       help='重置进度')
    parser.add_argument('--checkpoint-dir', '-c',
                       default="checkpoints",
                       help='检查点目录')
    parser.add_argument('--driver', '-d',
                       default=None,
                       help='指定驱动路径')
    parser.add_argument('--chrome', 
                       action='store_true',
                       help='强制使用Chrome')
    
    args = parser.parse_args()
    
    if args.reset:
        reset_progress(args.checkpoint_dir)
    
    if not os.path.exists(args.input):
        logger.error(f"输入文件不存在: {args.input}")
        return
    
    crawler = BaiduPatentCrawler(checkpoint_dir=args.checkpoint_dir)
    result = crawler.run(
        args.input, 
        args.output, 
        driver_path=args.driver,
        use_chrome=args.chrome
    )
    
    if result is not None:
        logger.info("✓ 爬虫任务完成！")
    else:
        logger.info("任务已暂停，已保存进度")


if __name__ == "__main__":
    main()