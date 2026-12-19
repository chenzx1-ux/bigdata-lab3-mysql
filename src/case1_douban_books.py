# -*- coding: utf-8 -*-
"""案例1：豆瓣图书（新书速递）爬取并存入 MySQL。

目标：http://www.bspider.top/doubanbook/
存储：spider.douban_book
"""
import time

import pymysql
import requests
from bs4 import BeautifulSoup

from config import DB_CONFIG

URL = "http://www.bspider.top/doubanbook/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


def get_html(url, retries=3):
    """请求页面，失败时重试（目标站点偶尔响应较慢）。"""
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=60)
            response.encoding = response.apparent_encoding
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as error:
            last_error = error
            print(f"第 {attempt} 次请求失败：{error}")
            time.sleep(2)
    raise last_error


def parse_books(html):
    """解析“虚构类”“非虚构类”两个列表，返回图书元组列表。"""
    soup = BeautifulSoup(html, "lxml")
    books, seen = [], set()

    for ul in soup.select("ul.cover-col-4"):
        h2 = ul.find_previous("h2")
        category = h2.get_text(strip=True).split("·")[0].strip() if h2 else ""
        for li in ul.select("li"):
            link = li.select_one("h2 a")
            if not link:
                continue
            title = link.get_text(strip=True)
            url = link.get("href", "")
            if not title or url in seen:
                continue
            seen.add(url)

            rating_el = li.select_one("p.rating span.font-small")
            rating = rating_el.get_text(strip=True) if rating_el else ""

            meta_el = li.select_one("p.color-gray")
            meta = meta_el.get_text(" ", strip=True) if meta_el else ""
            # 格式：作者 / 出版社 / 出版日期
            parts = [part.strip() for part in meta.split("/") if part.strip()]
            if len(parts) >= 3:
                pub_date, publisher = parts[-1], parts[-2]
                author = " / ".join(parts[:-2])
            elif len(parts) == 2:
                pub_date, publisher, author = parts[-1], "", parts[0]
            else:
                pub_date, publisher, author = "", "", meta

            intro_el = li.select_one("p.detail")
            intro = intro_el.get_text(" ", strip=True) if intro_el else ""
            books.append((category, title, rating, author, publisher,
                          pub_date, intro, url))
    return books


def save_books(books):
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE douban_book")
            cur.executemany(
                "INSERT INTO douban_book "
                "(category, title, rating, author, publisher, pub_date, intro, url) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                books,
            )
        conn.commit()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM douban_book")
            return cur.fetchone()[0]
    finally:
        conn.close()


def main():
    start = time.time()
    html = get_html(URL)
    books = parse_books(html)
    count = save_books(books)
    print(f"解析到 {len(books)} 本图书，已写入 spider.douban_book，共 {count} 条")
    print("-" * 80)
    for row in books[:5]:
        print(f"{row[0]:<5}{row[1]:<22}{row[2]:<8}{row[4]:<18}{row[5]}")
    print("-" * 80)
    print(f"耗时：{time.time() - start:.2f} 秒")


if __name__ == "__main__":
    main()
