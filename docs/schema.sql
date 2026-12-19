-- 实验3 MySQL 数据存储：数据库与数据表
-- 数据库：spider；表：info、douban_book、anjuke_house

CREATE DATABASE IF NOT EXISTS spider
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

USE spider;

-- 实验要求（2）：在 spider 库中创建 info 表，并用 Python 向表中新增数据
CREATE TABLE IF NOT EXISTS info (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  age INT,
  city VARCHAR(50)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 案例1：豆瓣图书（虚构类 / 非虚构类）
CREATE TABLE IF NOT EXISTS douban_book (
  id INT AUTO_INCREMENT PRIMARY KEY,
  category VARCHAR(20),
  title VARCHAR(100),
  rating VARCHAR(20),
  author VARCHAR(200),
  publisher VARCHAR(100),
  pub_date VARCHAR(20),
  intro TEXT,
  url VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 案例2：安居客二手房
CREATE TABLE IF NOT EXISTS anjuke_house (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200),
  layout VARCHAR(50),
  area VARCHAR(30),
  orientation VARCHAR(30),
  floor VARCHAR(50),
  build_year VARCHAR(30),
  community VARCHAR(100),
  district VARCHAR(50),
  address VARCHAR(200),
  agent VARCHAR(50),
  total_price VARCHAR(30),
  unit_price VARCHAR(30),
  url VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
