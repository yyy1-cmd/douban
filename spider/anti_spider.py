import time
import random
import requests
from fake_useragent import UserAgent


class AntiSpider:
    def __init__(self, config):
        self.config = config
        self.ua = UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0")
        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",

            "Connection": "keep-alive",
            "Referer": "https://movie.douban.com/",

            "Cookie": 'll="118254"; bid=_XkFHnjJW7E; _pk_id.100001.4cf6=d0b008805d5ab11a.1777924867.; __yadk_uid=bxjPpHKlW3BFBHMfvqKYQEC738Noog9r; _vwo_uuid_v2=D341749F9B7DF67A85F71880432D734B1|12cc1f261732ee4607a08ebba9217386; dbcl2="295063160:/1XwjBp7m8I"; ck=58qw; _pk_ref.100001.4cf6=%5B%22%22%2C%22%22%2C1778601633%2C%22https%3A%2F%2Faccounts.douban.com%2F%22%5D; _pk_ses.100001.4cf6=1; __utma=30149280.766876614.1777924867.1777924867.1778601633.2; __utmb=30149280.0.10.1778601633; __utmc=30149280; __utmz=30149280.1778601633.2.2.utmcsr=accounts.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utma=223695111.2119047153.1777924867.1777924867.1778601633.2; __utmb=223695111.0.10.1778601633; __utmc=223695111; __utmz=223695111.1778601633.2.2.utmcsr=accounts.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/; push_noty_num=0; push_doumail_num=0',
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
        })

    def get_headers(self):
        headers = {}
        if self.config.get("enable_random_ua", True):
            headers["User-Agent"] = self.ua.random
        return headers

    def get_proxy(self):
        if self.config.get("enable_proxy") and self.config.get("proxy_pool"):
            proxy = random.choice(self.config["proxy_pool"])
            return {"http": proxy, "https": proxy}
        return None

    def random_delay(self):
        delay = random.uniform(*self.config.get("delay_range", (1, 3)))
        print(f"  [AntiSpider] 随机延时 {delay:.2f} 秒...")
        time.sleep(delay)

    def request(self, url, method="GET", **kwargs):
        max_retries = self.config.get("max_retries", 3)
        timeout = self.config.get("timeout", 10)

        headers = self.get_headers()
        if "headers" in kwargs:
            headers.update(kwargs.pop("headers"))

        proxy = self.get_proxy()

        for attempt in range(1, max_retries + 1):
            try:
                self.random_delay()
                print(f"  [AntiSpider] 第 {attempt} 次请求: {url}")

                response = self.session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    proxies=proxy,
                    timeout=timeout,
                    **kwargs
                )
                response.raise_for_status()

                if "captcha" in response.text or "verify" in response.text:
                    print("  [AntiSpider] 警告：可能触发了验证码！")

                return response

            except requests.exceptions.RequestException as e:
                print(f"  [AntiSpider] 请求异常: {e}")
                if attempt == max_retries:
                    print("  [AntiSpider] 已达最大重试次数，放弃请求。")
                    raise
                time.sleep(2 ** attempt)

        return None

    def close(self):
        self.session.close()