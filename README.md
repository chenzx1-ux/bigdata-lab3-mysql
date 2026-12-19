# 大数据采集与处理 · 实验3 MySQL 数据存储

使用 `pymysql` 连接 MySQL，把豆瓣图书与安居客二手房数据写入数据库。

## 实验环境

- 课程：大数据采集与处理
- 班级：软件1242　姓名：陈钟翔
- Python 3.14 + pymysql 1.2.4 + requests + BeautifulSoup(lxml)
- MySQL 8.0.45（本机安装于 `D:\MySQL\MySQL Server 8.0`）

## MySQL 实例说明

本机 3306 端口的 MySQL 服务 root 密码未知，因此实验使用**独立实例**：

| 项目 | 值 |
| --- | --- |
| 端口 | 3307 |
| 数据目录 | `D:\mysql-lab3\data` |
| 用户 / 密码 | root / 空密码 |
| 启动脚本 | `scripts/start_lab_mysql.ps1` |
| 停止脚本 | `scripts/stop_lab_mysql.ps1` |

该实例用 `mysqld --initialize-insecure` 初始化，不修改原有 3306 服务，也不需要管理员权限。
机器重启后若 3307 未启动，先运行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_lab_mysql.ps1
```

## 目录结构

```
bigdata-lab3-mysql/
├── README.md
├── requirements.txt
├── docs/
│   └── schema.sql                  # 数据库与建表语句
├── scripts/
│   ├── start_lab_mysql.ps1
│   └── stop_lab_mysql.ps1
├── src/
│   ├── config.py                   # 数据库连接配置（3307）
│   ├── init_db.py                  # 建库、建表、向 info 表插入数据
│   ├── case1_douban_books.py       # 案例1：豆瓣图书爬取入库
│   └── case2_anjuke_houses.py      # 案例2：安居客二手房爬取入库
└── screenshots/                    # 运行与数据库截图
```

## 数据库设计

数据库：`spider`（utf8mb4）

| 表 | 用途 | 记录数 |
| --- | --- | --- |
| `info` | 实验要求（2）：Python 连接数据库后新增数据 | 3 |
| `douban_book` | 案例1：豆瓣新书速递（虚构类/非虚构类） | 40 |
| `anjuke_house` | 案例2：安居客重庆二手房 | 120 |

完整建表语句见 `docs/schema.sql`。

## 运行步骤

```powershell
# 1. 启动实验 MySQL 实例（若已启动可跳过）
powershell -ExecutionPolicy Bypass -File scripts/start_lab_mysql.ps1

# 2. 安装依赖
python -m pip install -r requirements.txt

# 3. 建库建表，并向 info 表插入数据
cd src
python init_db.py

# 4. 案例1：豆瓣图书
python case1_douban_books.py

# 5. 案例2：安居客二手房
python case2_anjuke_houses.py
```

## 运行结果

- `info`：3 条；
- `douban_book`：40 条（虚构类 20、非虚构类 20）；
- `anjuke_house`：120 条（2 页 × 60 条，重庆二手房）。

查询示例：

```sql
USE spider;
SELECT COUNT(*) FROM douban_book;
SELECT category, COUNT(*) FROM douban_book GROUP BY category;
SELECT COUNT(*) FROM anjuke_house;
SELECT district, COUNT(*) FROM anjuke_house GROUP BY district ORDER BY COUNT(*) DESC LIMIT 5;
```

## 关键点

1. **pymysql 四步**：`pymysql.connect()` 连接 → `conn.cursor()` 创建游标 → `cur.execute()/executemany()` 执行 SQL → `conn.commit()` 提交并关闭连接。
2. **参数字符串**：SQL 中使用 `%s` 占位符，值通过元组传入，避免拼接 SQL 和引号问题。
3. **豆瓣页面**：分类标题在 `h2`，图书列表在 `ul.cover-col-4 > li`；标题 `h2 a`、评分 `p.rating span.font-small`、作者/出版社/日期 `p.color-gray`、简介 `p.detail`。
4. **安居客反爬**：必须带浏览器 `User-Agent`、`Accept-Language`、`Referer`，否则返回“访问验证”页面；列表为 `div.property`，分页为 `?page=2`。
5. **中文与重复**：数据库、表和连接均使用 `utf8mb4`；每次运行前 `TRUNCATE`，并按链接去重。

## 说明

本项目仅用于大数据采集与处理课程实验，请勿用于高频抓取或商业用途。
