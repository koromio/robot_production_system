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
├── config.py                       # 全局配置
├── requirements.txt                # Python 依赖
├── README.md
│
├── forms/                          # Qt Designer 原始 UI 文件
│   ├── main_window.ui              # 主窗口
│   │
│   ├── pages/                      # 页面 UI
│   │   ├── dashboard.ui            # 首页
│   │   ├── customers.ui             # 客户管理
│   │   ├── products.ui              # 产品管理
│   │   ├── orders.ui                # 订单管理
│   │   ├── production.ui            # 生产管理
│   │   ├── inventory.ui             # 库存管理
│   │   ├── bom.ui                   # BOM 管理
│   │   ├── process_route.ui         # 工艺路线
│   │   └── statistics.ui            # 统计分析
│   │
│   └── dialogs/                    # 弹窗 UI
│       ├── customer_dialog.ui
│       ├── product_dialog.ui
│       └── order_dialog.ui
│
├── app/
│   ├── __init__.py
│   │
│   ├── ui_generated/               # Designer 生成的 Python 文件
│   │   ├── ui_main_window.py
│   │   ├── pages/
│   │   │   ├── ui_dashboard.py
│   │   │   ├── ui_customers.py
│   │   │   ├── ui_products.py
│   │   │   └── ...
│   │   └── dialogs/
│   │       ├── ui_customer_dialog.py
│   │       └── ...
│   │
│   ├── windows/                    # 窗口逻辑
│   │   └── main_window.py
│   │
│   ├── pages/                      # 页面逻辑
│   │   ├── dashboard_page.py
│   │   ├── customers_page.py
│   │   ├── products_page.py
│   │   ├── orders_page.py
│   │   ├── production_page.py
│   │   ├── inventory_page.py
│   │   ├── bom_page.py
│   │   ├── process_route_page.py
│   │   └── statistics_page.py
│   │
│   ├── dialogs/                    # 弹窗逻辑
│   │   ├── customer_dialog.py
│   │   ├── product_dialog.py
│   │   └── order_dialog.py
│   │
│   ├── components/                 # 可复用 UI 组件
│   │   ├── sidebar.py
│   │   ├── header.py
│   │   ├── kpi_card.py
│   │   ├── data_table.py
│   │   └── chart_widget.py
│   │
│   ├── services/                   # 业务逻辑
│   │   ├── customer_service.py
│   │   ├── product_service.py
│   │   ├── order_service.py
│   │   └── production_service.py
│   │
│   ├── repositories/               # 数据库访问
│   │   ├── customer_repository.py
│   │   ├── product_repository.py
│   │   ├── order_repository.py
│   │   └── production_repository.py
│   │
│   ├── database/                   # 数据库初始化及连接
│   │   ├── connection.py
│   │   └── schema.sql
│   │
│   ├── resources/                  # 静态资源
│   │   ├── icons/
│   │   ├── images/
│   │   ├── fonts/
│   │   └── styles/
│   │       ├── light.qss
│   │       └── dark.qss
│   │
│   └── utils/                      # 工具函数
│       ├── animations.py
│       ├── validators.py
│       └── helpers.py
│
├── database/
│   └── robot_production.db         # SQLite 数据库
│
├── scripts/
│   ├── compile_ui.ps1              # 批量编译 UI
│   └── build.ps1                   # 程序打包
│
└── tests/                          # 测试
    ├── test_database.py
    └── test_services.py
```
## 6. 演示账号
本项目为本地单机课程设计演示版，不设置登录账号。首次启动自动生成演示数据，可直接进入各模块操作。

## 7.未完善部分
- [ ] 图表输出
- [ ] BOM部分
- [ ] 美化界面
- [ ] 数据分析
