# 工业机器人生产管理系统

基于 Python 3 + PyQt6 + SQLite 的课程设计项目。

## 1. 环境要求
- Windows 10/11
- Python 3.10 或更高版本

## 2. 安装与运行
在项目根目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```
打包成exe文件：
```powershell
pyinstaller `
    --noconfirm `
    --clean `
    --windowed `
    --onefile `
    --name "工业机器人生产管理系统" `
    --icon "app.ico" `
    --add-data "database/schema.sql;database" `
    --add-data "app.ico;." `
    main.py
```
首次运行会自动创建 `database/robot_production.db` 并写入演示数据。

## 3. 功能模块
- 首页仪表盘：订单数、生产任务数、库存预警数、订单金额。
- 客户管理：客户信息增删改查。
- 产品/零部件管理：产品资料维护。
- 订单管理：订单及订单明细录入、查询。
- 生产管理：生产任务创建、进度更新。
- 库存管理：入库、出库、库存流水与安全库存预警。
- 数据报表：订单金额、生产完成率、库存分类统计，可导出 CSV。

## 4. 数据库说明
SQLite 不提供原生存储过程。项目用 `app/db.py` 中的 Python 事务函数封装相当于存储过程的业务操作；触发器负责库存流水变更时自动更新库存；视图通过 `INSTEAD OF INSERT/UPDATE/DELETE` 触发器实现可写操作。

## 5. 目录结构
```text
robot_production_system/
│
├── main.py                         # 程序入口
├── requirements.txt                # Python 依赖
├── README.md
├── app/
        ├── ui.py
        └── db.py
├── database/
        ├──schema.sql
        └── robot_production.db         # SQLite 数据库
```
## 6. 演示账号
本项目为本地单机课程设计演示版，不设置登录账号。首次启动自动生成演示数据，可直接进入各模块操作。

## 7.未完善部分
- [ ] 图表输出
- [ ] BOM部分
- [ ] 美化界面
- [ ] 数据分析
- [ ] 数据查询
- [ ] 数据排序
