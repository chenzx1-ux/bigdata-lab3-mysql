# -*- coding: utf-8 -*-
"""创建数据库 spider、数据表，并向 info 表插入示例数据。"""
import os

import pymysql

from config import DB_CONFIG

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_sql_file(path):
    with open(path, encoding="utf-8") as f:
        sql = f.read()
    # 去掉注释行，再按分号拆分语句
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    statements = [s.strip() for s in "\n".join(lines).split(";") if s.strip()]
    return statements


def main():
    # 1. 先不指定数据库，创建 spider 库
    conn = pymysql.connect(
        host=DB_CONFIG["host"], port=DB_CONFIG["port"], user=DB_CONFIG["user"],
        password=DB_CONFIG["password"], charset=DB_CONFIG["charset"],
    )
    with conn.cursor() as cur:
        cur.execute(
            "CREATE DATABASE IF NOT EXISTS spider DEFAULT CHARACTER SET utf8mb4"
        )
    conn.commit()
    conn.close()

    # 2. 连接 spider 库，建表
    conn = pymysql.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        for statement in run_sql_file(os.path.join(BASE, "docs", "schema.sql")):
            if statement.upper().startswith(("CREATE DATABASE", "USE ")):
                continue
            cur.execute(statement)
        # 3. 向 info 表新增数据（实验要求2）
        cur.execute("TRUNCATE TABLE info")
        cur.executemany(
            "INSERT INTO info (name, age, city) VALUES (%s, %s, %s)",
            [("张三", 20, "淮安"), ("李四", 22, "南京"), ("王五", 21, "上海")],
        )
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SHOW TABLES")
        tables = [row[0] for row in cur.fetchall()]
        cur.execute("SELECT * FROM info")
        rows = cur.fetchall()
    conn.close()

    print("数据库：spider")
    print("数据表：", ", ".join(tables))
    print("info 表记录数：", len(rows))
    for row in rows:
        print("  ", row)


if __name__ == "__main__":
    main()
