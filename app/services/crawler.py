import requests
from fake_useragent import UserAgent
import re
import json

class BaiduNewsCrawler:
    def __init__(self):
        self.base_url = "https://www.baidu.com/s"
        self.ua = UserAgent()

    def search(self, keyword):
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Cookie': 'BIDUPSID=705288F12963C6B4533EE5D224D164E6; PSTM=1757996823; BAIDUID=705288F12963C6B40E6BE5BCCB31479D:FG=1;'
        }
        
        params = {
            'rtt': '1',
            'bsst': '1',
            'cl': '2',
            'tn': 'news',
            'rsv_dl': 'ns_pc',
            'word': keyword
        }

        try:
            response = requests.get(self.base_url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 针对百度新闻结构变化，采用正则提取数据作为保底方案
            # 这种方式虽然不优雅，但在反爬或结构混淆严重时往往有效
            html = response.text
            results = []
            
            # 提取所有包含 data-tools 的 div，这通常是新闻项的特征
            # 查找 result-op 容器
            # 使用简单的字符串查找定位大致区域
            
            # 正则尝试匹配标题和链接
            # <h3 class="news-title_1YtI1"><a href="..." ...>Title</a></h3>
            # 或者 <a href="..." ... aria-label="标题：...">
            
            # 简化策略：直接寻找所有可能是新闻标题的链接
            # 百度新闻标题链接通常很长，且包含 target="_blank"
            
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            
            # 打印HTML结构用于调试（仅前5000字符）
            # print(soup.prettify()[:5000]) 
            
            # 最新观察到的结构：
            # 容器: <div class="result-op c-container xpath-log new-pmd" ...>
            # 标题: <h3 class="news-title_1YtI1"><a ...>
            # 摘要: <span class="c-font-normal-three c-color-text">
            # 来源: <span class="c-color-gray c-font-normal c-gap-right">
            
            # 使用更宽泛的查找
            containers = soup.find_all('div', class_=lambda x: x and 'result-op' in x)
            
            if not containers:
                # 尝试通过 id 查找 (result_op_1, result_op_2...)
                containers = soup.find_all('div', id=re.compile(r'result_op_\d+'))

            for container in containers:
                item = {}
                
                # 1. Title
                title_node = container.find('h3') or container.find('a', class_=lambda x: x and 'title' in x)
                if not title_node:
                     # 尝试直接找第一个带href的a标签
                     title_node = container.find('a', href=True)
                
                if title_node:
                    # 如果找到的是h3，再找里面的a
                    if title_node.name == 'h3':
                        link = title_node.find('a')
                        if link:
                            item['title'] = link.get_text(strip=True)
                            item['original_url'] = link.get('href')
                    else:
                        item['title'] = title_node.get_text(strip=True)
                        item['original_url'] = title_node.get('href')
                
                if not item.get('title') or not item.get('original_url'):
                    continue

                # 2. Summary
                summary_node = container.find(class_=lambda x: x and ('abstract' in x or 'content' in x or 'font-normal' in x))
                if summary_node:
                    item['summary'] = summary_node.get_text(strip=True)
                else:
                    item['summary'] = ''

                # 3. Source
                source_node = container.find(class_=lambda x: x and ('source' in x or 'author' in x or 'color-gray' in x))
                if source_node:
                    item['source'] = source_node.get_text(strip=True).split()[0] # 简单分割取第一部分
                else:
                    item['source'] = '百度资讯'

                # 4. Cover
                img_node = container.find('img')
                if img_node:
                    item['cover'] = img_node.get('src')
                else:
                    item['cover'] = ''

                results.append(item)

            return results

        except Exception as e:
            print(f"Crawler error: {e}")
            return []
