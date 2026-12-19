# -*- coding: utf-8 -*-
"""数据库连接配置。

本机已有 MySQL 8.0 服务占用 3306（root 密码未知），
因此实验使用独立实例：D:\\mysql-lab3，端口 3307，root 空密码。
"""

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3307,
    "user": "root",
    "password": "",
    "database": "spider",
    "charset": "utf8mb4",
}
