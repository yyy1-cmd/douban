import os
import hashlib
from urllib.parse import urlparse
from spider.anti_spider import AntiSpider
from config import IMAGE_DIR, ANTI_SPIDER_CONFIG


class ImageDownloader:
    def __init__(self):
        self.anti_spider = AntiSpider(ANTI_SPIDER_CONFIG)

    def download(self, url, filename=None, referer="https://movie.douban.com/"):
        if not url:
            return None

        if not filename:
            ext = os.path.splitext(urlparse(url).path)[1] or ".jpg"
            filename = hashlib.md5(url.encode()).hexdigest() + ext

        filepath = os.path.join(IMAGE_DIR, filename)

        if os.path.exists(filepath):
            print(f"  [ImageDownloader] 已存在，跳过: {filename}")
            return filepath

        try:
            headers = {"Referer": referer}
            resp = self.anti_spider.request(url, headers=headers, stream=True)

            with open(filepath, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            print(f"  [ImageDownloader] 下载成功: {filename}")
            return filepath

        except Exception as e:
            print(f"  [ImageDownloader] 下载失败 {url}: {e}")
            return None

    def batch_download(self, url_list, referer="https://movie.douban.com/"):
        print(f"[ImageDownloader] 开始批量下载 {len(url_list)} 张图片...")
        results = []
        for url in url_list:
            path = self.download(url, referer=referer)
            if path:
                results.append(path)
        print(f"[ImageDownloader] 完成，成功下载 {len(results)} 张")
        return results

    def close(self):
        self.anti_spider.close()