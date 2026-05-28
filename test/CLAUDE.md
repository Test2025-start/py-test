# Azkaban ETL 项目规则

## 项目模式：.sh / .job / .sql 三件套

本项目采用 Azkaban 调度框架，每个 ETL 任务由三个文件协作完成：

| 文件类型 | 位置 | 用途 |
|---------|------|------|
| `.sh` | `function/`、`conf/` | 环境配置与公共函数库（日期变量、Hive连接、分区参数） |
| `.job` | `flow/` | Azkaban 任务定义，声明 type=command 及 dependencies（DAG 依赖） |
| `.sql` | `kernel/` | 核心 ETL 逻辑，INSERT OVERWRITE TABLE ... SELECT ... FROM 语句 |

## 文件命名规范

- SQL 文件名：`job_insert_{db}_{table}.sql`（不含库名中的点号，点号替换为下划线）
- Job 文件名：与对应 SQL 文件名一致，扩展名为 `.job`，即 `job_insert_{db}_{table}.job`
- Job 名（在 dependencies 中引用）：去掉 `.job` 后缀的文件名
- 例：`job_insert_vdm_oc_pub_o_vms_vehicle_info.sql` → job 名为 `job_insert_vdm_oc_pub_o_vms_vehicle_info`

## 表血缘与 Job 依赖映射规则

### 1. 表血缘提取（从 SQL 文件）

每条 SQL 存在两种表引用：
- **目标表**（TARGET）：`INSERT OVERWRITE TABLE db.table` — 本 SQL 产出的表
- **源表**（SOURCE）：`FROM db.table` / `JOIN db.table` — 本 SQL 依赖的输入表

### 2. 表 → Job 反向索引

扫描所有 SQL 文件，构建「表 → 产出该表的 Job」映射：
```
db.table → job_insert_{db}_{table}
```
其中 `db.table` 中的 `.` 替换为 `_`，前缀 `job_insert_`。

### 3. 依赖检测逻辑

对每对 (SQL, Job)：
1. 从 SQL 提取所有 **源表**（SOURCE tables）
2. 对每个源表，查「表→Job」索引，找到产出它的 Job 名
3. 对比该 Job 名是否出现在 `.job` 文件的 `dependencies=` 列表中
4. 分为两类输出：
   - **已配置**：Job 名已在 dependencies 中
   - **未配置**：Job 名不在 dependencies 中（需要补齐）

### 4. 特殊情况

- **ODS 层源表**（如 `ods_vms.o_vehicle_info`）：ODS 表由外部同步任务导入，本项目可能没有对应的 INSERT Job。此类依赖在索引中查不到时标记为「外部依赖」，不要求配置。
- **协调节点**（如 `all_sync.job`）：type=command 但不对应具体 SQL，其 dependencies 是手工编排的，不参与自动检测。
- **同一表被多个 SQL 产出**：索引保留最后一个（或报冲突警告）。
- **源表有别名**：`FROM db.table alias` → 正则正确提取 `db.table`，忽略别名。

## SQL 解析正则

```
目标表：INSERT\s+(?:OVERWRITE|INTO)\s+TABLE\s+(\S+?)(?:\s*\(|\s+PARTITION|\s*;|$)
源表：  (?:FROM|JOIN)\s+(\w+\.\w+)(?:\s+\w+)?\s*
```

以上正则忽略 SQL 注释和字符串内容，需在解析前做预处理。

## Job 文件解析规则

```
dependencies=job_a,job_b,job_c
```

- 每行一个 key=value
- dependencies 的值是逗号分隔的 job 名列表
- 无依赖时写作 `dependencies=`（值为空）或不写该行
