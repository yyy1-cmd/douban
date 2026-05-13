from spider.request_spider import RequestSpider
from spider.selenium_spider import SeleniumSpider
from spider.image_downloader import ImageDownloader


def main():
    print("=" * 50)
    print("豆瓣电影爬虫 - 成员A 模块一键运行")
    print("=" * 50)

    # 1. requests 静态爬取 Top250
    request_spider = RequestSpider()
    movies = request_spider.crawl_top250()
    request_spider.close()

    # 2. 下载所有电影海报（250 张）
    if movies:
        downloader = ImageDownloader()
        img_urls = [m["img_url"] for m in movies if m.get("img_url")]
        print(f"[main] 准备下载 {len(img_urls)} 张海报...")
        downloader.batch_download(img_urls)
        downloader.close()

    # 3. Selenium 批量抓取详情页
    if movies:
        selenium_spider = SeleniumSpider()


        # 抓前 5 部
        detail_urls = [m["link"] for m in movies[:5] if m.get("link")]

        # 全部
        # detail_urls = [m["link"] for m in movies if m.get("link")]

        selenium_spider.crawl_details_batch(detail_urls)
        selenium_spider.close()

    print("\n" + "=" * 50)
    print("所有任务执行完毕！")
    print("数据保存在 ./data/ 目录")
    print("图片保存在 ./images/ 目录")
    print("=" * 50)


if __name__ == "__main__":
    main()
