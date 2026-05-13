import json
import time
import os
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import DETAIL_URL, DATA_DIR, SELENIUM_CONFIG


class SeleniumSpider:
    def __init__(self):
        self.config = SELENIUM_CONFIG
        self.driver = None
        self._init_driver()

    def _init_driver(self):
        """初始化 Edge 浏览器（无头模式）"""
        options = Options()
        if self.config.get("headless", True):
            options.add_argument("--headless")

        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")

        driver_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "msedgedriver.exe")
        service = Service(driver_path)
        self.driver = webdriver.Edge(service=service, options=options)

        self.driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        })

        self.driver.implicitly_wait(self.config.get("implicit_wait", 10))
        self.driver.set_page_load_timeout(self.config.get("page_load_timeout", 20))
        print("[SeleniumSpider] Edge 浏览器驱动初始化完成")

    def _crawl_single(self, url):
        """内部方法：抓取单个详情页"""
        print(f"[SeleniumSpider] 正在打开: {url}")
        data = {"url": url}

        try:
            self.driver.get(url)
            wait = WebDriverWait(self.driver, 15)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))

            # 滚动触发懒加载
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)

            # 片名
            try:
                data["title"] = self.driver.find_element(By.TAG_NAME, "h1").find_element(By.TAG_NAME, "span").text
            except:
                data["title"] = "未知"

            # 评分
            try:
                data["rating"] = self.driver.find_element(By.CSS_SELECTOR, ".rating_num").text
            except:
                data["rating"] = "无评分"

            # 影片信息（导演、演员、类型等）
            try:
                data["info"] = self.driver.find_element(By.ID, "info").text
            except:
                data["info"] = ""

            # 展开完整简介
            try:
                more_btn = self.driver.find_element(By.CSS_SELECTOR, ".indent .pl")
                if more_btn and "展开" in more_btn.text:
                    more_btn.click()
                    time.sleep(1)
            except:
                pass

            try:
                data["summary"] = self.driver.find_element(By.CSS_SELECTOR, "[property='v:summary']").text
            except:
                data["summary"] = ""

            # 前 5 条热门短评
            comments = []
            try:
                comment_elements = self.driver.find_elements(By.CSS_SELECTOR, ".comment-item .short")[:5]
                for c in comment_elements:
                    comments.append(c.text)
            except:
                pass
            data["hot_comments"] = comments

            print(f"  -> 成功抓取: {data.get('title', '未知')}")
            return data

        except Exception as e:
            print(f"  -> 抓取失败: {e}")
            return {"url": url, "error": str(e)}

    def crawl_detail(self, url=None):
        """抓取单个详情页（兼容原来的调用方式）"""
        url = url or DETAIL_URL
        data = self._crawl_single(url)

        output_path = f"{DATA_DIR}/detail_dynamic.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[SeleniumSpider] 单部详情保存至: {output_path}")
        return data

    def crawl_details_batch(self, url_list):
        """批量抓取多部详情页（复用同一个浏览器）"""
        print(f"[SeleniumSpider] 开始批量抓取 {len(url_list)} 部详情页...")
        results = []

        for idx, url in enumerate(url_list, 1):
            print(f"\n[{idx}/{len(url_list)}]")
            result = self._crawl_single(url)
            results.append(result)

            # 每部之间随机延时，降低反爬
            if idx < len(url_list):
                delay = random.uniform(2, 5)
                print(f"  [AntiSpider] 批量延时 {delay:.2f} 秒...")
                time.sleep(delay)

        # 统一保存
        output_path = f"{DATA_DIR}/details_batch.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"\n[SeleniumSpider] 批量完成！共 {len(results)} 部，保存至: {output_path}")
        return results

    def close(self):
        if self.driver:
            self.driver.quit()
            print("[SeleniumSpider] Edge 浏览器已关闭")