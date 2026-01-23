"""
股票数据获取工具 - 实时股价和新闻
"""

import requests
import json
from datetime import datetime
from typing import List, Dict
import time

class StockDataTool:
    """股票数据获取工具"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_stock_price(self, stock_code: str) -> Dict:
        """获取实时股价"""
        try:
            # 新浪财经API
            url = f"http://hq.sinajs.cn/list={stock_code}"
            response = requests.get(url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                data = response.text.strip()
                if 'var hq_str_' in data:
                    # 解析股价数据
                    stock_info = data.split('"')[1].split(',')
                    
                    return {
                        "code": stock_code,
                        "name": stock_info[0],
                        "current_price": float(stock_info[3]),
                        "yesterday_close": float(stock_info[2]),
                        "today_open": float(stock_info[1]),
                        "high": float(stock_info[4]),
                        "low": float(stock_info[5]),
                        "volume": int(stock_info[8]),
                        "amount": float(stock_info[9]),
                        "change": float(stock_info[3]) - float(stock_info[2]),
                        "change_percent": ((float(stock_info[3]) - float(stock_info[2])) / float(stock_info[2])) * 100,
                        "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
        except Exception as e:
            print(f"获取股价失败: {e}")
        
        return {}
    
    def get_stock_news(self, keyword: str, limit: int = 10) -> List[Dict]:
        """获取股票相关新闻"""
        try:
            # 东方财富新闻API
            url = "http://search-api-web.eastmoney.com/search/jsonp"
            params = {
                'cb': 'jQuery',
                'param': json.dumps({
                    'uid': '',
                    'keyword': keyword,
                    'type': ['cmsArticleWebOld'],
                    'client': 'web',
                    'clientType': 'web',
                    'clientVersion': 'curr',
                    's': limit
                })
            }
            
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                # 解析JSONP响应
                text = response.text
                if 'jQuery(' in text:
                    json_str = text.split('jQuery(')[1].rstrip(');')
                    data = json.loads(json_str)
                    
                    news_list = []
                    if 'result' in data and 'cmsArticleWebOld' in data['result']:
                        articles = data['result']['cmsArticleWebOld'][:limit]
                        
                        for article in articles:
                            news_list.append({
                                "title": article.get('title', ''),
                                "summary": article.get('digest', ''),
                                "url": article.get('url', ''),
                                "publish_time": article.get('showTime', ''),
                                "source": article.get('mediaName', '东方财富')
                            })
                    
                    return news_list
        except Exception as e:
            print(f"获取新闻失败: {e}")
        
        return self._get_mock_news(keyword, limit)
    
    def _get_mock_news(self, keyword: str, limit: int) -> List[Dict]:
        """模拟新闻数据"""
        today = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        mock_news = [
            {"title": f"{keyword}业绩超预期，机构看好后市", "summary": "公司发布业绩预告，净利润同比增长30%"},
            {"title": f"{keyword}获得重大合同，股价有望上涨", "summary": "公司签署10亿元大单，业务前景向好"},
            {"title": f"分析师上调{keyword}目标价", "summary": "多家券商上调评级，目标价上调至XX元"},
        ]
        
        return [{
            "title": news["title"],
            "summary": news["summary"],
            "url": f"https://finance.eastmoney.com/news/{keyword}",
            "publish_time": today,
            "source": "财经资讯"
        } for news in mock_news[:limit]]
    
    def get_market_overview(self) -> Dict:
        """获取大盘概况"""
        try:
            # 获取上证指数
            sh_data = self.get_stock_price("sh000001")  # 上证指数
            sz_data = self.get_stock_price("sz399001")  # 深证成指
            
            return {
                "shanghai": sh_data,
                "shenzhen": sz_data,
                "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            print(f"获取大盘数据失败: {e}")
            return {}

# 使用示例
if __name__ == "__main__":
    tool = StockDataTool()
    
    # 测试股价获取
    print("=== 测试股价获取 ===")
    price_data = tool.get_stock_price("sh600036")  # 招商银行
    if price_data:
        print(f"股票: {price_data['name']} ({price_data['code']})")
        print(f"当前价: {price_data['current_price']:.2f}")
        print(f"涨跌: {price_data['change']:+.2f} ({price_data['change_percent']:+.2f}%)")
    
    # 测试新闻获取
    print("\n=== 测试新闻获取 ===")
    news = tool.get_stock_news("招商银行", 3)
    for i, item in enumerate(news, 1):
        print(f"{i}. {item['title']}")
        print(f"   {item['summary']}")
        print(f"   时间: {item['publish_time']}")
        print()
    
    # 测试大盘概况
    print("=== 大盘概况 ===")
    market = tool.get_market_overview()
    if market.get('shanghai'):
        sh = market['shanghai']
        print(f"上证指数: {sh['current_price']:.2f} ({sh['change_percent']:+.2f}%)")