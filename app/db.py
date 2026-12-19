from pathlib import Path
import sys
# import shutil
import sqlite3
from datetime import date, timedelta

# 判断程序运行环境
if getattr(sys, "frozen", False):
    # 打包后：数据库放在 EXE 同级目录
    APP_DIR = Path(sys.executable).resolve().parent

    # PyInstaller 解压资源所在目录
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    # 开发环境：项目根目录
    APP_DIR = Path(__file__).resolve().parents[1]
    RESOURCE_DIR = APP_DIR


# 外置数据库路径：始终位于 EXE 同级 database 文件夹
DB_DIR = APP_DIR / "database"
DB_PATH = DB_DIR / "robot_production.db"

# SQL 建表文件可以随程序一起打包
SCHEMA_PATH = RESOURCE_DIR / "database" / "schema.sql"


def connect():
    """
    连接到数据库，确保数据库目录存在。

    Returns:
        sqlite3.Connection: 数据库连接对象。
    """
    DB_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """
    初始化数据库，创建数据库文件并执行 schema.sql 脚本。
    """
    DB_DIR.mkdir(parents=True, exist_ok=True)

    # 如果数据库不存在，创建新数据库并初始化
    if not DB_PATH.exists():
        conn = connect()
        try:
            conn.executescript(
                SCHEMA_PATH.read_text(encoding="utf-8")
            )
            seed_demo_data(conn)
            conn.commit()
        #保证连接一定被关闭
        finally:
            conn.close()
    else:
        # 已有数据库不重新初始化，避免覆盖用户数据
        pass

def seed_demo_data(conn):
    """
    向数据库中插入演示数据。
    """
    customers = [
        ("华东自动化设备有限公司","张工","13800000001","上海市"),
        ("智造科技（苏州）有限公司","李工","13800000002","苏州市"),
        ("精密装备研究院","王工","13800000003","南京市")
    ]
    conn.executemany("INSERT INTO customer(customer_name,contact,phone,address) VALUES(?,?,?,?)", customers)
    items = [
        ("RB-100","六轴工业机器人","产品","负载10kg，工作半径1400mm","台",68000),
        ("PT-001","机器人底座","自制件","铸铁结构","件",1200),
        ("AR-002","上臂组件","自制件","铝合金焊接件","件",2600),
        ("JT-003","关节减速器","外购件","精密RV减速器","台",3800),
        ("MT-004","伺服电机","外购件","750W交流伺服","台",1600),
        ("CB-005","控制柜","自制件","标准控制柜","套",4200),
        ("ST-006","结构钢板","原材料","Q235，厚度10mm","kg",8.5),
        ("EL-007","编码器","外购件","绝对值编码器","个",450)
    ]
    conn.executemany("""INSERT INTO item(item_code,item_name,item_type,specification,unit,unit_cost)
                        VALUES(?,?,?,?,?,?)""", items)
    # BOM：机器人由底座、上臂、关节减速器、电机、控制柜构成。
    conn.executemany("INSERT INTO bom(parent_item_id,child_item_id,quantity) VALUES(?,?,?)", [
        (1,2,1),(1,3,1),(1,4,6),(1,5,6),(1,6,1),(3,7,12),(4,8,1)
    ])
    processes = [("下料",1.2,"按图纸下料"),("机加工",2.5,"关键尺寸加工"),
                 ("焊接",3.0,"结构件焊接"),("表面处理",1.0,"喷涂与防锈"),
                 ("装配调试",5.0,"总装及精度调试")]
    conn.executemany("INSERT INTO process(process_name,standard_hours,description) VALUES(?,?,?)", processes)
    conn.executemany("INSERT INTO routing(item_id,process_id,sequence_no) VALUES(?,?,?)", [
        (2,1,1),(2,2,2),(2,4,3),(3,1,1),(3,3,2),(3,4,3),(1,5,1)
    ])
    today = date.today()
    orders = [
        (1,today.isoformat(),(today+timedelta(days=30)).isoformat(),"生产中","首批试制订单"),
        (2,(today-timedelta(days=3)).isoformat(),(today+timedelta(days=20)).isoformat(),"待排产","常规采购")
    ]
    conn.executemany("INSERT INTO sales_order(customer_id,order_date,delivery_date,status,remark) VALUES(?,?,?,?,?)", orders)
    conn.executemany("INSERT INTO order_detail(order_id,item_id,quantity,unit_price) VALUES(?,?,?,?)", [
        (1,1,3,72000),(2,1,2,71000)
    ])
    conn.executemany("""INSERT INTO production_order(detail_id,planned_quantity,completed_quantity,start_date,plan_end_date,status)
                        VALUES(?,?,?,?,?,?)""", [
        (1,3,1,today.isoformat(),(today+timedelta(days=20)).isoformat(),"生产中"),
        (2,2,0,None,(today+timedelta(days=18)).isoformat(),"未开始")
    ])
    # 建立库存初值，再通过流水入库触发器增加库存。
    for item_id, qty, safety in [(2,20,5),(3,12,4),(4,18,6),(5,15,6),(6,5,2),(7,500,100),(8,30,10)]:
        conn.execute("INSERT INTO inventory(item_id,quantity,safety_stock) VALUES(?,?,?)",(item_id,0,safety))
        conn.execute("""INSERT INTO inventory_transaction(item_id,transaction_type,quantity,note)
                        VALUES(?,'入库',?,'系统初始化库存')""",(item_id,qty))

# 以下函数是 SQLite 环境下的“存储过程式”业务封装，均使用参数化 SQL 和事务。
def add_customer(name, contact="", phone="", address=""):
    """
    向数据库中添加客户信息。

    Args:
        name (str): 客户名称。
        contact (str): 联系人。
        phone (str): 电话号码。
        address (str): 地址。
    """
    with connect() as c:
        c.execute("INSERT INTO customer(customer_name,contact,phone,address) VALUES(?,?,?,?)",
                  (name,contact,phone,address))

def update_customer(customer_id, name, contact, phone, address):
    """
    更新客户信息。

    Args:
        customer_id (int): 客户ID。
        name (str): 客户名称。
        contact (str): 联系人。
        phone (str): 电话号码。
        address (str): 地址。
    """
    with connect() as c:
        c.execute("""UPDATE customer SET customer_name=?,contact=?,phone=?,address=?
                     WHERE customer_id=?""",(name,contact,phone,address,customer_id))

def delete_customer(customer_id):
    """
    删除客户信息。

    Args:
        customer_id (int): 客户ID。
    """
    with connect() as c:
        c.execute("DELETE FROM customer WHERE customer_id=?",(customer_id,))

def add_item(code, name, kind, spec, unit, cost):
    """
    向数据库中添加物品信息。

    Args:
        code (str): 物品代码。
        name (str): 物品名称。
        kind (str): 物品类型。
        spec (str): 规格。
        unit (str): 单位。
        cost (float): 单价。
    """
    with connect() as c:
        c.execute("""INSERT INTO item(item_code,item_name,item_type,specification,unit,unit_cost)
                     VALUES(?,?,?,?,?,?)""",(code,name,kind,spec,unit,cost))

def update_item(item_id, code, name, kind, spec, unit, cost):
    """
    更新物品信息。

    Args:
        item_id (int): 物品ID。
        code (str): 物品代码。
        name (str): 物品名称。
        kind (str): 物品类型。
        spec (str): 规格。
        unit (str): 单位。
        cost (float): 单价。
    """
    with connect() as c:
        c.execute("""UPDATE item SET item_code=?,item_name=?,item_type=?,specification=?,unit=?,unit_cost=?
                     WHERE item_id=?""",(code,name,kind,spec,unit,cost,item_id))

def delete_item(item_id):
    """
    删除物品信息。

    Args:
        item_id (int): 物品ID。
    """
    with connect() as c:
        c.execute("DELETE FROM item WHERE item_id=?",(item_id,))

def create_order(customer_id, item_id, quantity, unit_price, delivery_date, remark=""):
    """
    创建销售订单。

    Args:
        customer_id (int): 客户ID。
        item_id (int): 物品ID。
        quantity (int): 数量。
        unit_price (float): 单价。
        delivery_date (str): 交货日期。
        remark (str): 备注。

    Returns:
        int: 订单ID。
    """
    with connect() as c:
        cur = c.execute("""INSERT INTO sales_order(customer_id,order_date,delivery_date,status,remark)
                           VALUES(?,date('now','localtime'),?,'待排产',?)""",
                        (customer_id,delivery_date,remark))
        order_id = cur.lastrowid
        cur = c.execute("""INSERT INTO order_detail(order_id,item_id,quantity,unit_price)
                           VALUES(?,?,?,?)""",(order_id,item_id,quantity,unit_price))
        return cur.lastrowid

def create_production(detail_id, planned_qty, end_date):
    """
    创建生产订单。

    Args:
        detail_id (int): 订单详情ID。
        planned_qty (int): 计划数量。
        end_date (str): 结束日期。
    """
    with connect() as c:
        c.execute("""INSERT INTO production_order(detail_id,planned_quantity,plan_end_date,status)
                     VALUES(?,?,?,'未开始')""",(detail_id,planned_qty,end_date))

def update_production(production_id, completed, status):
    """
    更新生产订单。

    Args:
        production_id (int): 生产订单ID。
        completed (int): 已完成数量。
        status (str): 状态。
    """
    with connect() as c:
        row = c.execute("SELECT planned_quantity FROM production_order WHERE production_id=?",
                        (production_id,)).fetchone()
        if not row:
            raise ValueError("生产任务不存在")
        if completed < 0 or completed > row["planned_quantity"]:
            raise ValueError("完成数量必须在 0 与计划数量之间")
        c.execute("""UPDATE production_order SET completed_quantity=?,status=?,
                     start_date=COALESCE(start_date,date('now','localtime'))
                     WHERE production_id=?""",(completed,status,production_id))

def add_inventory_transaction(item_id, kind, quantity, note=""):
    """
    添加入库事务。

    Args:
        item_id (int): 物品ID。
        kind (str): 事务类型。
        quantity (int): 数量。
        note (str): 备注。
    """
    if quantity <= 0:
        raise ValueError("出入库数量必须大于 0")
    with connect() as c:
        c.execute("""INSERT INTO inventory_transaction(item_id,transaction_type,quantity,note)
                     VALUES(?,?,?,?)""",(item_id,kind,quantity,note))

def fetch_all(sql, params=()):
    """
    执行 SQL 查询并返回所有结果。

    Args:
        sql (str): SQL 语句。
        params (tuple): SQL 语句中的参数。

    Returns:
        list: 查询结果的列表。
    """
    with connect() as c:
        return [dict(r) for r in c.execute(sql,params).fetchall()]

def fetch_one(sql, params=()):
    """
    执行 SQL 查询并返回单个结果。

    Args:
        sql (str): SQL 语句。
        params (tuple): SQL 语句中的参数。

    Returns:
        dict: 查询结果的字典。
    """
    with connect() as c:
        row = c.execute(sql,params).fetchone()
        return dict(row) if row else None
