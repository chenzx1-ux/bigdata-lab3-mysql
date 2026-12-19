# -*- coding: utf-8 -*-
"""案例2：安居客二手房信息爬取并存入 MySQL。

目标：http://www.bspider.top/anjuke/
存储：spider.anjuke_house
"""
import time

import pymysql
import requests
from bs4 import BeautifulSoup

from config import DB_CONFIG

URL = "http://www.bspider.top/anjuke/"
PAGES = 2                      # 每页 60 条，爬取前 2 页
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "http://www.bspider.top/",
}


def get_html(page):
    url = URL if page == 1 else f"{URL}?page={page}"
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.encoding = response.apparent_encoding
    response.raise_for_status()
    return response.text


def parse_houses(html):
    soup = BeautifulSoup(html, "lxml")
    houses, seen = [], set()

    for item in soup.select("div.property"):
        link = item.select_one("a.property-ex")
        title_el = item.select_one(".property-content-title-name")
        if not link or not title_el:
            continue
        url = link.get("href", "")
        title = title_el.get_text(strip=True)
        if not title or url in seen:
            continue
        seen.add(url)

        basic = item.select_one(
            "div.property-content-info:not(.property-content-info-comm)"
        )
        texts = [
            p.get_text(" ", strip=True)
            for p in basic.select("p.property-content-info-text")
        ] if basic else []
        texts += [""] * (5 - len(texts))
        layout, area, orientation, floor, build_year = texts[:5]

        community_el = item.select_one(".property-content-info-comm-name")
        community = community_el.get_text(strip=True) if community_el else ""

        address_el = item.select_one(".property-content-info-comm-address")
        full_address = address_el.get_text(" ", strip=True) if address_el else ""
        parts = full_address.split()
        district = parts[0] if parts else ""
        address = " ".join(parts[1:]) if len(parts) > 1 else full_address

        extra = item.select(".property-extra-text")
        agent = extra[0].get_text(strip=True) if extra else ""

        total_el = item.select_one(".property-price-total")
        total_price = total_el.get_text(" ", strip=True) if total_el else ""
        unit_el = item.select_one(".property-price-average")
        unit_price = unit_el.get_text(" ", strip=True) if unit_el else ""

        houses.append((title, layout, area, orientation, floor, build_year,
                       community, district, address, agent,
                       total_price, unit_price, url))
    return houses


def save_houses(houses):
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE anjuke_house")
            cur.executemany(
                "INSERT INTO anjuke_house "
                "(title, layout, area, orientation, floor, build_year, community, "
                "district, address, agent, total_price, unit_price, url) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                houses,
            )
        conn.commit()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM anjuke_house")
            return cur.fetchone()[0]
    finally:
        conn.close()


def main():
    start = time.time()
    all_houses = []
    for page in range(1, PAGES + 1):
        html = get_html(page)
        houses = parse_houses(html)
        print(f"第 {page} 页：解析 {len(houses)} 条")
        all_houses += houses

    count = save_houses(all_houses)
    print(f"共写入 spider.anjuke_house，数据库共 {count} 条")
    print("-" * 80)
    for row in all_houses[:5]:
        print(f"{row[6]:<22}{row[7]:<6}{row[10]:<10}{row[11]:<14}{row[0][:30]}")
    print("-" * 80)
    print(f"耗时：{time.time() - start:.2f} 秒")


if __name__ == "__main__":
    main()
