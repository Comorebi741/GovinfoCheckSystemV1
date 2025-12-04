from app.services.crawler import BaiduNewsCrawler
import json

def test_crawler():
    crawler = BaiduNewsCrawler()
    keyword = "南充"
    print(f"Start crawling for keyword: {keyword}...")
    
    results = crawler.search(keyword)
    
    print(f"Found {len(results)} results:")
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    test_crawler()
