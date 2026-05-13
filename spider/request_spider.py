import json
import re
from bs4 import BeautifulSoup
from spider.anti_spider import AntiSpider
from config import TOP250_URL, DATA_DIR, ANTI_SPIDER_CONFIG


class RequestSpider:
    def __init__(self):
        self.anti_spider = AntiSpider(ANTI_SPIDER_CONFIG)
        self.movies = []

    def parse_page(self, html):
        soup = BeautifulSoup(html, "lxml")
        items = soup.find_all("div", class_="item")
        print(f"[调试] 本页找到 {len(items)} 个电影条目")

        page_movies = []
        for idx, item in enumerate(items):
            try:
                rank = item.find("em").text.strip() if item.find("em") else "?"

                title_tag = item.find("span", class_="title")
                title = title_tag.text.strip() if title_tag else "未知标题"

                other_titles = [t.text.strip() for t in item.find_all("span", class_="title")]
                all_titles = " / ".join(other_titles) if other_titles else title

                rating_tag = item.find("span", class_="rating_num")
                rating = rating_tag.text.strip() if rating_tag else "无评分"

                # ====== 修复评价人数：三重保险 ======
                rating_count = "0人评价"

                # 方式1：在item的HTML字符串里直接匹配（最可靠）
                item_html = str(item)
                match = re.search(r'(\d{3,})人评价', item_html)  # 至少3位数字
                if match:
                    rating_count = match.group(0)

                # # 方式2：如果方式1失败，在item文本里匹配
                # if rating_count == "0人评价":
                #     item_text = item.get_text(separator=' ', strip=True)
                #     match = re.search(r'(\d{3,})\s*人评价', item_text)
                #     if match:
                #         rating_count = match.group(0)
                #
                # # 方式3：遍历所有文本节点兜底
                # if rating_count == "0人评价":
                #     for text in item.stripped_strings:
                #         if "人评价" in text:
                #             m = re.search(r'(\d{3,})人评价', text)
                #             if m:
                #                 rating_count = m.group(0)
                #                 break
                # =====================================

                link_tag = item.find("a")
                link = link_tag["href"] if link_tag and link_tag.has_attr("href") else ""

                img_tag = item.find("img")
                img_url = img_tag["src"] if img_tag and img_tag.has_attr("src") else ""

                # ====== 修复推荐语 ======
                quote = "无"
                quote_tag = item.find("span", class_="inq")
                if quote_tag:
                    quote = quote_tag.get_text(strip=True)
                else:
                    quote_p = item.find("p", class_="quote")
                    if quote_p:
                        quote = quote_p.get_text(strip=True)
                # =====================================

                movie = {
                    "rank": rank,
                    "title": title,
                    "all_titles": all_titles,
                    "rating": rating,
                    "rating_count": rating_count,
                    "link": link,
                    "img_url": img_url,
                    "quote": quote,
                }
                page_movies.append(movie)
                print(f"    [RequestSpider] {rank}. {title} | {rating}分 | {rating_count} | {quote}")

            except Exception as e:
                print(f"    [RequestSpider] 第{idx+1}项解析失败: {e}")
                continue

        return page_movies

    def crawl_top250(self):
        print("[RequestSpider] 开始爬取豆瓣 Top250...")

        for page in range(0, 250, 25):
            url = f"{TOP250_URL}?start={page}&filter="
            try:
                resp = self.anti_spider.request(url)
                movies = self.parse_page(resp.text)
                self.movies.extend(movies)
            except Exception as e:
                print(f"  [RequestSpider] 第 {page // 25 + 1} 页失败: {e}")
                continue

        output_path = f"{DATA_DIR}/top250.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)

        print(f"[RequestSpider] 完成！共抓取 {len(self.movies)} 部电影，数据保存至: {output_path}")
        return self.movies

    def close(self):
        self.anti_spider.close()