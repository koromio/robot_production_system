import csv
# from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QLineEdit,
    QComboBox, QFormLayout, QDialog, QDoubleSpinBox, QSpinBox, QDateEdit,
    QGroupBox, QFileDialog, QHeaderView
)
from PyQt6.QtGui import QFont
from datetime import date, timedelta
from . import db

class RecordDialog(QDialog):
    """
    通用记录编辑对话框。

    根据传入的字段配置动态生成表单，支持文本框、下拉框、
    整数输入框和浮点数输入框。

    Attributes:
        values (dict): 保存字段名称与对应输入控件的映射关系。
    """
    def __init__(self, title, fields, parent=None):
        """
        初始化记录编辑对话框。

        Args:
            title (str): 对话框标题。
            fields (list): 表单字段配置，每个元素包含：
                - key: 字段名称
                - label: 字段显示标签
                - kind: 输入控件类型
                - options: 下拉框选项
            parent (QWidget, optional): 父窗口，默认为 None。
        """
        super().__init__(parent)

        self.setWindowTitle(title)
        self.values = {}

        #创建主布局
        layout = QVBoxLayout(self)
        form = QFormLayout()

        # 遍历字段配置，创建输入控件并添加到表单布局
        for key, label, kind, options in fields:
            if kind == "combo":
                w = QComboBox()
                w.addItems(options)
            elif kind == "int":
                w = QSpinBox(); w.setRange(1, 1000000)
            elif kind == "float":
                w = QDoubleSpinBox(); w.setRange(0, 100000000); w.setDecimals(2)
            else:
                w = QLineEdit()

            # 保存控件到 values 字典
            self.values[key] = w

            # 将控件添加到表单布局
            form.addRow(label, w)

        layout.addLayout(form)

        # 添加按钮布局
        buttons = QHBoxLayout()
        ok = QPushButton("确定")
        cancel = QPushButton("取消")

        # 连接按钮点击事件
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)

        buttons.addWidget(ok)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

    def data(self):
        """
        返回表单数据

        :return: 表单数据字典
        """
        result = {}
        for k,w in self.values.items():
            if isinstance(w,QComboBox): result[k] = w.currentText()
            elif isinstance(w,(QSpinBox,QDoubleSpinBox)): result[k] = w.value()
            else: result[k] = w.text().strip()
        return result

class MainWindow(QMainWindow):
    """
    主窗口类

    :param parent: 父窗口
    """
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        self.setWindowTitle("工业机器人生产管理系统")
        self.resize(1180, 760)
        self.setStyleSheet("""
            /* ==================== 全局 ==================== */
            QWidget {
                color: #263445;
                font-family: "Microsoft YaHei";
                font-size: 10pt;
            }

            QMainWindow {
                background-color: #f3f6fa;
            }

            /* ==================== 页面和标签 ==================== */
            QTabWidget::pane {
                border: 1px solid #d8e0e9;
                background-color: #ffffff;
                border-radius: 6px;
            }

            QTabBar::tab {
                background-color: #e9eef5;
                color: #43536a;
                padding: 11px 22px;
                margin-right: 3px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }

            QTabBar::tab:selected {
                background-color: #ffffff;
                color: #1769aa;
                font-weight: bold;
            }

            QTabBar::tab:hover {
                background-color: #dce8f5;
                color: #1769aa;
            }

            /* ==================== 按钮 ==================== */
            QPushButton {
                background-color: #1769aa;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0e548b;
            }

            QPushButton:pressed {
                background-color: #0a426e;
            }

            QPushButton:disabled {
                background-color: #cbd5e1;
                color: #64748b;
            }

            /* ==================== 输入框 ==================== */
            QLineEdit,
            QComboBox,
            QSpinBox,
            QDoubleSpinBox,
            QDateEdit {
                background-color: #ffffff;
                color: #263445;
                selection-background-color: #1769aa;
                selection-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                padding: 7px;
                min-height: 20px;
            }

            QLineEdit:focus,
            QComboBox:focus,
            QSpinBox:focus,
            QDoubleSpinBox:focus,
            QDateEdit:focus {
                border: 1px solid #2585d0;
            }

            QLineEdit:disabled,
            QComboBox:disabled,
            QSpinBox:disabled,
            QDoubleSpinBox:disabled,
            QDateEdit:disabled {
                background-color: #edf1f5;
                color: #8793a3;
            }

            /* ==================== 下拉列表 ==================== */
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #263445;
                selection-background-color: #dbeafe;
                selection-color: #174b7a;
                border: 1px solid #cbd5e1;
                outline: none;
            }

            /* ==================== 表格 ==================== */
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f7f9fc;
                color: #263445;
                gridline-color: #e5eaf0;
                border: 1px solid #d8e0e9;
                selection-background-color: #dbeafe;
                selection-color: #174b7a;
            }

            QTableWidget::item {
                color: #263445;
                padding: 6px;
            }

            QTableWidget::item:selected {
                background-color: #dbeafe;
                color: #174b7a;
            }

            QHeaderView::section {
                background-color: #edf2f7;
                color: #34465c;
                padding: 9px;
                border: none;
                border-bottom: 1px solid #d8e0e9;
                font-weight: bold;
            }

            /* ==================== 分组框 ==================== */
            QGroupBox {
                background-color: #ffffff;
                color: #263445;
                border: 1px solid #d8e0e9;
                border-radius: 6px;
                margin-top: 12px;
                padding: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                color: #1769aa;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }

            /* ==================== 标签文字 ==================== */
            QLabel {
                color: #263445;
                background-color: transparent;
            }

            /* ==================== 对话框 ==================== */
            QDialog {
                background-color: #f7f9fc;
                color: #263445;
            }

            QMessageBox {
                background-color: #ffffff;
                color: #263445;
            }

            QMessageBox QLabel {
                color: #263445;
            }

            /* ==================== 滚动条 ==================== */
            QScrollBar:vertical {
                background-color: #f1f4f8;
                width: 10px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #bdc9d8;
                min-height: 25px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #91a4ba;
            }

            QScrollBar:horizontal {
                background-color: #f1f4f8;
                height: 10px;
                margin: 0;
            }

            QScrollBar::handle:horizontal {
                background-color: #bdc9d8;
                min-width: 25px;
                border-radius: 4px;
            }

            /* ==================== 提示框 ==================== */
            QToolTip {
                background-color: #ffffff;
                color: #263445;
                border: 1px solid #cbd5e1;
                padding: 5px;
            }
        """)
        root = QWidget(); self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        header = QLabel("工业机器人生产管理系统")
        header.setFont(QFont("Microsoft YaHei", 20, QFont.Weight.Bold))
        header.setStyleSheet("color:#17324d;padding:12px;")
        layout.addWidget(header)
        self.tabs = QTabWidget(); layout.addWidget(self.tabs)
        self.build_dashboard()
        self.build_customers()
        self.build_items()
        self.build_orders()
        self.build_production()
        self.build_inventory()
        self.build_reports()
        self.refresh_all()

    def table_page(self, title, columns):
        """
        创建表格页面

        :param title: 页面标题
        :param columns: 表格列名列表
        :return: 页面、表格和布局
        """
        page = QWidget(); v = QVBoxLayout(page)
        top = QHBoxLayout(); label = QLabel(title); label.setFont(QFont("Microsoft YaHei",14,QFont.Weight.Bold))
        top.addWidget(label); top.addStretch()
        v.addLayout(top)
        table = QTableWidget(0,len(columns)); table.setHorizontalHeaderLabels(columns)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v.addWidget(table)
        return page, table, v

    def fill(self, table, rows):
        """
        填充表格数据

        :param table: 表格对象
        :param rows: 数据行列表
        """
        table.setRowCount(0)
        for row in rows:
            r = table.rowCount(); table.insertRow(r)
            vals = list(row.values())
            for c,val in enumerate(vals):
                table.setItem(r,c,QTableWidgetItem("" if val is None else str(val)))

    def selected_id(self, table):
        """
        获取当前选中行的ID

        :param table: 表格对象
        :return: 选中行的ID，或None
        """
        row = table.currentRow()
        if row < 0: return None
        return int(table.item(row,0).text())

    def message_error(self, fn):
        """
        执行操作并捕获异常

        :param fn: 要执行的函数
        """
        try:
            fn()
            self.refresh_all()
        except Exception as e:
            QMessageBox.critical(self,"操作失败",str(e))

    def build_dashboard(self):
        """
        构建首页概览页面
        """
        page=QWidget(); v=QVBoxLayout(page)
        title=QLabel("生产经营概览"); title.setFont(QFont("Microsoft YaHei",16,QFont.Weight.Bold)); v.addWidget(title)
        self.dashboard_text=QLabel(); self.dashboard_text.setStyleSheet("font-size:16px;line-height:2;padding:18px;background:white;border:1px solid #dce3eb;")
        self.dashboard_text.setAlignment(Qt.AlignmentFlag.AlignTop|Qt.AlignmentFlag.AlignLeft)
        v.addWidget(self.dashboard_text); v.addStretch()
        self.tabs.addTab(page,"首页概览")

    def build_customers(self):
        """
        构建客户信息管理页面
        """
        page,self.customer_table,v=self.table_page("客户信息管理",["编号","客户名称","联系人","联系电话","地址"])
        bar=QHBoxLayout()
        for text,fn in [("新增",self.add_customer),("修改",self.edit_customer),("删除",self.remove_customer),("刷新",self.refresh_customers)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); v.insertLayout(1,bar); self.tabs.addTab(page,"客户管理")

    def build_items(self):
        """
        构建产品与零部件管理页面
        """
        page,self.item_table,v=self.table_page("产品与零部件管理",["编号","物料编码","名称","类型","规格","单位","成本"])
        bar=QHBoxLayout()
        for text,fn in [("新增",self.add_item),("修改",self.edit_item),("删除",self.remove_item),("刷新",self.refresh_items)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); v.insertLayout(1,bar); self.tabs.addTab(page,"产品管理")

    def build_orders(self):
        """
        构建客户订单汇总页面
        """
        page,self.order_table,v=self.table_page("客户订单汇总",["订单号","客户","下单日期","交付日期","状态","订单金额"])
        bar=QHBoxLayout()
        for text,fn in [("新增订单",self.add_order),("刷新",self.refresh_orders)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); v.insertLayout(1,bar); self.tabs.addTab(page,"订单管理")

    def build_production(self):
        """
        构建生产任务管理页面
        """
        page,self.production_table,v=self.table_page("生产任务管理",["任务号","订单明细号","产品","计划数量","完成数量","开始日期","计划完工","状态"])
        bar=QHBoxLayout()
        for text,fn in [("新增任务",self.add_production),("更新进度",self.edit_production),("刷新",self.refresh_production)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); v.insertLayout(1,bar); self.tabs.addTab(page,"生产管理")

    def build_inventory(self):
        """
        构建库存及安全库存预警页面
        """
        page,self.inventory_table,v=self.table_page("库存及安全库存预警",["库存号","物料","库存数量","安全库存"])
        bar=QHBoxLayout()
        for text,fn in [("入库",lambda:self.stock("入库")),("出库",lambda:self.stock("出库")),("刷新",self.refresh_inventory)]:
            b=QPushButton(text); b.clicked.connect(fn); bar.addWidget(b)
        bar.addStretch(); v.insertLayout(1,bar); self.tabs.addTab(page,"库存管理")

    def build_reports(self):
        """
        构建统计报表页面
        """
        page=QWidget(); v=QVBoxLayout(page)
        title=QLabel("统计报表"); title.setFont(QFont("Microsoft YaHei",15,QFont.Weight.Bold)); v.addWidget(title)
        self.report_label=QLabel("统计信息将在此显示"); self.report_label.setStyleSheet("background:white;padding:18px;font-size:14px;")
        v.addWidget(self.report_label)
        row=QHBoxLayout()
        export=QPushButton("导出订单报表 CSV"); export.clicked.connect(self.export_orders)
        row.addWidget(export); row.addStretch(); v.addLayout(row); v.addStretch()
        self.tabs.addTab(page,"数据报表")

    def refresh_all(self):
        """
        刷新所有页面数据
        """
        self.refresh_dashboard(); self.refresh_customers(); self.refresh_items()
        self.refresh_orders(); self.refresh_production(); self.refresh_inventory(); self.refresh_reports()

    def refresh_dashboard(self):
        """
        刷新仪表盘数据
        """
        x=db.fetch_one("""SELECT
          (SELECT COUNT(*) FROM sales_order) orders,
          (SELECT COUNT(*) FROM production_order) tasks,
          (SELECT COUNT(*) FROM inventory i WHERE i.quantity<i.safety_stock) warnings,
          (SELECT COALESCE(SUM(quantity*unit_price),0) FROM order_detail) amount""")
        self.dashboard_text.setText(
            f"订单总数：{x['orders']}\n生产任务数：{x['tasks']}\n库存预警物料数：{x['warnings']}\n订单总金额：¥{x['amount']:,.2f}\n\n"
            "业务流程：客户下单 → 产品结构与物料核算 → 生产排程 → 加工装配 → 成品交付。"
        )

    def refresh_customers(self):
        """
        刷新客户管理数据
        """
        self.fill(self.customer_table,db.fetch_all("SELECT customer_id,customer_name,contact,phone,address FROM customer ORDER BY customer_id"))

    def refresh_items(self):
        """
        刷新产品与零部件管理数据
        """
        self.fill(self.item_table,db.fetch_all("SELECT item_id,item_code,item_name,item_type,specification,unit,unit_cost FROM item ORDER BY item_id"))

    def refresh_orders(self):
        """
        刷新订单管理数据
        """
        self.fill(self.order_table,db.fetch_all("SELECT order_id,customer_name,order_date,delivery_date,status,printf('%.2f',total_amount) FROM v_order_summary ORDER BY order_id DESC"))

    def refresh_production(self):
        """
        刷新生产管理数据
        """
        self.fill(self.production_table,db.fetch_all("""SELECT p.production_id,p.detail_id,i.item_name,p.planned_quantity,
          p.completed_quantity,p.start_date,p.plan_end_date,p.status
          FROM production_order p JOIN order_detail d ON p.detail_id=d.detail_id
          JOIN item i ON d.item_id=i.item_id ORDER BY p.production_id DESC"""))

    def refresh_inventory(self):
        """
        刷新库存管理数据
        """
        self.fill(self.inventory_table,db.fetch_all("""SELECT v.inventory_id,i.item_name,v.quantity,v.safety_stock
          FROM inventory v JOIN item i ON v.item_id=i.item_id ORDER BY i.item_name"""))

    def refresh_reports(self):
        """
        刷新数据报表
        """
        a=db.fetch_one("SELECT COALESCE(SUM(quantity*unit_price),0) amount FROM order_detail")["amount"]
        p=db.fetch_one("SELECT COALESCE(SUM(planned_quantity),0) planned,COALESCE(SUM(completed_quantity),0) done FROM production_order")
        warnings=db.fetch_all("""SELECT i.item_name,v.quantity,v.safety_stock FROM inventory v JOIN item i ON i.item_id=v.item_id
                                 WHERE v.quantity<v.safety_stock""")
        rate=(p["done"]/p["planned"]*100) if p["planned"] else 0
        warning_text="；".join(f"{r['item_name']}（{r['quantity']}/{r['safety_stock']}）" for r in warnings) or "无"
        self.report_label.setText(f"订单总金额：¥{a:,.2f}\n生产计划总量：{p['planned']}\n累计完工数量：{p['done']}\n生产完成率：{rate:.1f}%\n库存预警：{warning_text}")

    def add_customer(self):
        """
        新增客户
        """
        d=RecordDialog("新增客户",[("name","客户名称","text",None),("contact","联系人","text",None),("phone","电话","text",None),("address","地址","text",None)],self)
        if d.exec():
            x=d.data(); self.message_error(lambda:db.add_customer(x["name"],x["contact"],x["phone"],x["address"]))
    def edit_customer(self):
        """
        修改客户
        """
        i=self.selected_id(self.customer_table)
        if not i: return QMessageBox.information(self,"提示","请先选择客户")
        row=db.fetch_one("SELECT * FROM customer WHERE customer_id=?",(i,))
        d=RecordDialog("修改客户",[("name","客户名称","text",None),("contact","联系人","text",None),("phone","电话","text",None),("address","地址","text",None)],self)
        for k in d.values: d.values[k].setText(str(row[{"name":"customer_name","contact":"contact","phone":"phone","address":"address"}[k]] or ""))
        if d.exec():
            x=d.data(); self.message_error(lambda:db.update_customer(i,x["name"],x["contact"],x["phone"],x["address"]))
    def remove_customer(self):
        """
        删除客户
        """
        i=self.selected_id(self.customer_table)
        if i: self.message_error(lambda:db.delete_customer(i))
    def add_item(self):
        """
        新增物料
        """
        d=RecordDialog("新增物料",[("code","编码","text",None),("name","名称","text",None),("kind","类型","combo",["产品","自制件","外购件","原材料"]),("spec","规格","text",None),("unit","单位","text",None),("cost","单位成本","float",None)],self)
        if d.exec():
            x=d.data(); self.message_error(lambda:db.add_item(x["code"],x["name"],x["kind"],x["spec"],x["unit"] or "件",x["cost"]))
    def edit_item(self):
        """
        修改物料
        """
        i=self.selected_id(self.item_table)
        if not i: return QMessageBox.information(self,"提示","请先选择物料")
        row=db.fetch_one("SELECT * FROM item WHERE item_id=?",(i,))
        d=RecordDialog("修改物料",[("code","编码","text",None),("name","名称","text",None),("kind","类型","combo",["产品","自制件","外购件","原材料"]),("spec","规格","text",None),("unit","单位","text",None),("cost","单位成本","float",None)],self)
        for k,val in zip(["code","name","kind","spec","unit","cost"],["item_code","item_name","item_type","specification","unit","unit_cost"]):
            w=d.values[k]
            if isinstance(w,QComboBox): w.setCurrentText(row[val])
            elif isinstance(w,QDoubleSpinBox): w.setValue(row[val])
            else: w.setText(str(row[val] or ""))
        if d.exec():
            x=d.data(); self.message_error(lambda:db.update_item(i,x["code"],x["name"],x["kind"],x["spec"],x["unit"],x["cost"]))
    def remove_item(self):
        """
        删除物料
        """
        i=self.selected_id(self.item_table)
        if i: self.message_error(lambda:db.delete_item(i))
    def add_order(self):
        """
        新增订单
        """
        customers=db.fetch_all("SELECT customer_id,customer_name FROM customer")
        items=db.fetch_all("SELECT item_id,item_name,unit_cost FROM item WHERE item_type='产品'")
        if not customers or not items: return QMessageBox.warning(self,"提示","请先建立客户和产品资料")
        d=RecordDialog("新增订单",[("customer","客户","combo",[f"{r['customer_id']} - {r['customer_name']}" for r in customers]),
            ("item","产品","combo",[f"{r['item_id']} - {r['item_name']}" for r in items]),
            ("qty","数量","int",None),("price","单价","float",None),("delivery","交付日期","text",None),("remark","备注","text",None)],self)
        d.values["delivery"].setText((date.today()+timedelta(days=30)).isoformat())
        d.values["price"].setValue(items[0]["unit_cost"])
        if d.exec():
            x=d.data(); cid=int(x["customer"].split(" - ")[0]); iid=int(x["item"].split(" - ")[0])
            self.message_error(lambda:db.create_order(cid,iid,x["qty"],x["price"],x["delivery"],x["remark"]))
    def add_production(self):
        """
        新增生产任务
        """
        details=db.fetch_all("""SELECT d.detail_id,i.item_name,d.quantity FROM order_detail d JOIN item i ON d.item_id=i.item_id
                                LEFT JOIN production_order p ON p.detail_id=d.detail_id
                                WHERE p.production_id IS NULL""")
        if not details: return QMessageBox.information(self,"提示","没有尚未建立生产任务的订单明细")
        d=RecordDialog("新增生产任务",[("detail","订单明细","combo",[f"{r['detail_id']} - {r['item_name']}（{r['quantity']}件）" for r in details]),
            ("qty","计划数量","int",None),("end","计划完工日期","text",None)],self)
        d.values["end"].setText((date.today()+timedelta(days=20)).isoformat())
        if d.exec():
            x=d.data(); detail=int(x["detail"].split(" - ")[0])
            self.message_error(lambda:db.create_production(detail,x["qty"],x["end"]))
    def edit_production(self):
        """
        修改生产进度
        """
        i=self.selected_id(self.production_table)
        if not i: return QMessageBox.information(self,"提示","请先选择生产任务")
        row=db.fetch_one("SELECT * FROM production_order WHERE production_id=?",(i,))
        d=RecordDialog("更新生产进度",[("done","完成数量","int",None),("status","状态","combo",["未开始","生产中","已完工","已暂停"])],self)
        d.values["done"].setValue(row["completed_quantity"]); d.values["status"].setCurrentText(row["status"])
        if d.exec():
            x=d.data(); self.message_error(lambda:db.update_production(i,x["done"],x["status"]))
    def stock(self,kind):
        """
        库存操作
        """
        items=db.fetch_all("SELECT item_id,item_name FROM item WHERE item_type<>'产品'")
        if not items: return
        d=RecordDialog(kind+"操作",[("item","物料","combo",[f"{r['item_id']} - {r['item_name']}" for r in items]),
            ("qty","数量","float",None),("note","备注","text",None)],self)
        if d.exec():
            x=d.data(); iid=int(x["item"].split(" - ")[0])
            self.message_error(lambda:db.add_inventory_transaction(iid,kind,x["qty"],x["note"]))
    def export_orders(self):
        """
        导出订单报表
        """
        path,_=QFileDialog.getSaveFileName(self,"导出订单报表","订单报表.csv","CSV 文件 (*.csv)")
        if not path: return
        rows=db.fetch_all("SELECT * FROM v_order_summary ORDER BY order_id")
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()) if rows else ["order_id"])
            w.writeheader(); w.writerows(rows)
        QMessageBox.information(self,"完成","订单报表已导出。")
