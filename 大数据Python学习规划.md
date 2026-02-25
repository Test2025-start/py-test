# 大数据开发 · Python 半年学习规划

按周拆解，每周一个小目标 + 一个小练习，适合从「会一点 Python」到「能写 PySpark / 调度 / 数仓对接」。

---

## 第 1～2 周：Python 基础巩固

| 项目 | 内容 |
|------|------|
| **语法** | 列表/字典/集合、循环与条件、函数、异常 `try/except` |
| **文件与路径** | `open()` 读写、`pathlib.Path`、编码 `utf-8` |
| **小练习** | 写一个脚本：读本地 CSV，统计行数、某列最大值，结果打印或写回文件 |

**建议**：你现在的爬虫项目就是在练「请求 + 解析 + 写文件」，可以继续加：把爬到的数据存成 CSV。

---

## 第 3～4 周：pandas 入门

| 项目 | 内容 |
|------|------|
| **安装** | `pip install pandas` |
| **核心** | `pd.read_csv` / `read_excel`、`df.head()` / `shape` / `dtypes`、`df['列名']`、`df[df['列'] > 值]` |
| **常用** | `groupby`、`agg`、`merge`、`drop_duplicates`、`fillna` |
| **小练习** | 用 pandas 读你爬虫存的 CSV，按「作者」分组统计名言条数，结果存新 CSV |

---

## 第 5～6 周：SQL 与数据库连接

| 项目 | 内容 |
|------|------|
| **SQL** | `SELECT / WHERE / GROUP BY / JOIN / 子查询`，在 MySQL 或 PostgreSQL 里练 |
| **Python 连库** | `pymysql` 或 `psycopg2`：`connect` → `cursor` → `execute(SQL)` → `fetchall()` |
| **小练习** | 用 Python 执行一条 `SELECT`，把结果转成 pandas DataFrame，再做个简单统计 |

---

## 第 7～8 周：PySpark 入门（本地）

| 项目 | 内容 |
|------|------|
| **安装** | `pip install pyspark`（先本地单机即可） |
| **核心** | `SparkSession.builder.getOrCreate()`、`spark.read.csv()`、`df.show()` / `printSchema()` |
| **操作** | `select` / `filter` / `groupBy` / `agg`、`withColumn`、`join` |
| **小练习** | 用 PySpark 读一个 CSV，做一次 `groupBy` + `agg`，结果 `write.csv()` 或 `show()` |

你项目里已有 `testSpark.py`，可以在此基础上改成「读 CSV → 聚合 → 输出」。

---

## 第 9～10 周：PySpark 进阶

| 项目 | 内容 |
|------|------|
| **SQL** | `df.createOrReplaceTempView("表名")`，`spark.sql("SELECT ...")` |
| **Window** | `Window.partitionBy().orderBy()`，`row_number()`、`rank()` |
| **UDF** | 用 `udf` 或 `@udf` 写简单函数，在 `withColumn` 里用 |
| **小练习** | 用 Spark SQL 或 DataFrame API 实现「按作者统计名言数，并给出排名」 |

---

## 第 11～12 周：存储与格式（HDFS / 对象存储 / Parquet）

| 项目 | 内容 |
|------|------|
| **概念** | HDFS、S3/OSS 等对象存储、Parquet 列式存储 |
| **PySpark** | `spark.read.parquet()`、`df.write.parquet()`、`df.write.mode("overwrite")` |
| **本地模拟** | 没有集群时，用本地路径写 Parquet，用 PySpark 读回来验证 |
| **小练习** | 把之前爬虫或 pandas 处理好的数据，用 PySpark 写成 Parquet，再读回并 `show()` |

---

## 第 13～14 周：Kafka 入门（可选）

| 项目 | 内容 |
|------|------|
| **概念** | 主题、分区、生产者/消费者 |
| **Python** | `kafka-python` 或 `confluent-kafka`：发几条消息、消费几条消息 |
| **小练习** | 本地起一个 Kafka（或用 Docker），用 Python 生产者发 10 条消息，消费者打印出来 |

---

## 第 15～16 周：Airflow 入门

| 项目 | 内容 |
|------|------|
| **概念** | DAG、Task、调度周期、依赖关系 |
| **环境** | 本地用 `pip install apache-airflow` 或 Docker 起一个 Airflow |
| **写 DAG** | 用 Python 写一个 DAG：一个任务执行一条 Shell 命令或跑一个 Python 脚本 |
| **小练习** | 写一个 DAG，每天跑一次你之前的爬虫脚本 `crawler_demo_self.py` |

---

## 第 17～20 周：综合小项目（选做）

| 项目 | 内容 |
|------|------|
| **方向 A** | 爬虫定时跑 → 数据落盘（CSV/Parquet）→ PySpark 清洗聚合 → 结果写库或写文件 |
| **方向 B** | 用 Airflow 调度：每天跑 PySpark 任务读某目录 Parquet，聚合后写另一张表或文件 |
| **方向 C** | Kafka 生产者模拟日志 → 消费者用 PySpark Streaming（或批量）消费并简单聚合 |

---

## 库与工具速查

| 用途 | 库/工具 | 安装 |
|------|---------|------|
| 数据分析（本地） | pandas | `pip install pandas` |
| 大数据计算 | PySpark | `pip install pyspark` |
| 数据库 | pymysql / psycopg2 | `pip install pymysql` 等 |
| 列式存储 | PyArrow | `pip install pyarrow`（PySpark 常用） |
| 消息队列 | kafka-python | `pip install kafka-python` |
| 调度 | Apache Airflow | `pip install apache-airflow`（或 Docker） |
| 爬虫 / 请求 | requests, BeautifulSoup | 你已在用 |

---

## 建议学习节奏

- **每天**：30 分钟～1 小时写代码或看文档。  
- **每周**：至少完成当周「小练习」一次，代码保存在项目里。  
- **每 2 周**：回顾前两周代码，试着用「更规范」的写法重写一小段（函数拆分、命名、注释）。

坚持半年后，你就能独立完成：**用 Python 写爬虫/ETL、用 PySpark 做批处理、用 Airflow 做调度**，达到大数据开发岗位的入门要求。  
有某一周想展开成「具体代码示例」或「题目」，可以随时说。
