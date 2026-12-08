"""Selenium browser tests for the Universal Library live site.

Run:  python selenium_tests.py
Tests the deployed app in a real (headless) Chrome browser.
Set LIBRARY_URL to point at a different deployment if needed.
"""
import os
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("LIBRARY_URL", "http://100.53.237.77")


class LibrarySeleniumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        options = webdriver.ChromeOptions()
        chrome_binary = os.environ.get("CHROME_BINARY", "")
        if chrome_binary:
            options.binary_location = chrome_binary
        proxy = os.environ.get("LIBRARY_PROXY") or os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        if proxy:
            options.add_argument(f"--proxy-server={proxy}")
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        driver_path = os.environ.get("CHROMEDRIVER_PATH", "")
        if driver_path:
            service = webdriver.ChromeService(executable_path=driver_path)
            cls.driver = webdriver.Chrome(options=options, service=service)
        else:
            cls.driver = webdriver.Chrome(options=options)
        cls.wait = WebDriverWait(cls.driver, 15)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def test_01_home_page_loads_with_items(self):
        self.driver.get(BASE_URL + "/")
        self.assertIn("Library", self.driver.title + self.driver.page_source)
        # catalog renders at least one media item card/link
        links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/media/']")
        self.assertGreater(len(links), 0)

    def test_02_search_filters_catalog(self):
        self.driver.get(BASE_URL + "/")
        box = self.wait.until(EC.presence_of_element_located((By.NAME, "q")))
        box.clear()
        box.send_keys("Nosferatu")
        box.send_keys(Keys.RETURN)
        self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "a[href*='/media/']")))
        self.assertIn("Nosferatu", self.driver.page_source)

    def test_03_open_media_detail_page(self):
        self.driver.get(BASE_URL + "/")
        link = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "a[href*='/media/']")))
        title_text = link.text.strip()
        link.click()
        self.wait.until(EC.url_contains("/media/"))
        self.assertIn("/media/", self.driver.current_url)
        if title_text:
            self.assertIn(title_text.split("\n")[0], self.driver.page_source)

    def test_04_books_page_loads(self):
        self.driver.get(BASE_URL + "/books/")
        self.assertEqual(self.driver.execute_script("return document.readyState"), "complete")
        self.assertIn("book", self.driver.page_source.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
