PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL UNIQUE,
    contact TEXT,
    phone TEXT,
    address TEXT
);

CREATE TABLE IF NOT EXISTS item (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_code TEXT NOT NULL UNIQUE,
    item_name TEXT NOT NULL,
    item_type TEXT NOT NULL CHECK(item_type IN ('产品','自制件','外购件','原材料')),
    specification TEXT,
    unit TEXT NOT NULL DEFAULT '件',
    unit_cost REAL NOT NULL DEFAULT 0 CHECK(unit_cost >= 0)
);

CREATE TABLE IF NOT EXISTS sales_order (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    delivery_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT '待排产'
        CHECK(status IN ('待排产','生产中','已完成','已交付','已取消')),
    remark TEXT,
    FOREIGN KEY(customer_id) REFERENCES customer(customer_id)
);

CREATE TABLE IF NOT EXISTS order_detail (
    detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price REAL NOT NULL CHECK(unit_price >= 0),
    FOREIGN KEY(order_id) REFERENCES sales_order(order_id) ON DELETE CASCADE,
    FOREIGN KEY(item_id) REFERENCES item(item_id)
);

CREATE TABLE IF NOT EXISTS bom (
    bom_id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_item_id INTEGER NOT NULL,
    child_item_id INTEGER NOT NULL,
    quantity REAL NOT NULL CHECK(quantity > 0),
    UNIQUE(parent_item_id, child_item_id),
    CHECK(parent_item_id <> child_item_id),
    FOREIGN KEY(parent_item_id) REFERENCES item(item_id),
    FOREIGN KEY(child_item_id) REFERENCES item(item_id)
);

CREATE TABLE IF NOT EXISTS process (
    process_id INTEGER PRIMARY KEY AUTOINCREMENT,
    process_name TEXT NOT NULL UNIQUE,
    standard_hours REAL NOT NULL DEFAULT 0 CHECK(standard_hours >= 0),
    description TEXT
);

CREATE TABLE IF NOT EXISTS routing (
    routing_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    process_id INTEGER NOT NULL,
    sequence_no INTEGER NOT NULL,
    UNIQUE(item_id, sequence_no),
    FOREIGN KEY(item_id) REFERENCES item(item_id),
    FOREIGN KEY(process_id) REFERENCES process(process_id)
);

CREATE TABLE IF NOT EXISTS production_order (
    production_id INTEGER PRIMARY KEY AUTOINCREMENT,
    detail_id INTEGER NOT NULL,
    planned_quantity INTEGER NOT NULL CHECK(planned_quantity > 0),
    completed_quantity INTEGER NOT NULL DEFAULT 0
        CHECK(completed_quantity >= 0 AND completed_quantity <= planned_quantity),
    start_date TEXT,
    plan_end_date TEXT,
    status TEXT NOT NULL DEFAULT '未开始'
        CHECK(status IN ('未开始','生产中','已完工','已暂停')),
    FOREIGN KEY(detail_id) REFERENCES order_detail(detail_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS inventory (
    inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL UNIQUE,
    quantity REAL NOT NULL DEFAULT 0 CHECK(quantity >= 0),
    safety_stock REAL NOT NULL DEFAULT 0 CHECK(safety_stock >= 0),
    FOREIGN KEY(item_id) REFERENCES item(item_id)
);

CREATE TABLE IF NOT EXISTS inventory_transaction (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    production_id INTEGER,
    transaction_type TEXT NOT NULL CHECK(transaction_type IN ('入库','出库')),
    quantity REAL NOT NULL CHECK(quantity > 0),
    transaction_time TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    note TEXT,
    FOREIGN KEY(item_id) REFERENCES item(item_id),
    FOREIGN KEY(production_id) REFERENCES production_order(production_id)
);

CREATE INDEX IF NOT EXISTS idx_order_customer ON sales_order(customer_id);
CREATE INDEX IF NOT EXISTS idx_order_date ON sales_order(order_date);
CREATE INDEX IF NOT EXISTS idx_detail_order ON order_detail(order_id);
CREATE INDEX IF NOT EXISTS idx_production_status ON production_order(status);
CREATE INDEX IF NOT EXISTS idx_transaction_item_time ON inventory_transaction(item_id, transaction_time);

-- 库存流水新增时自动更新库存；库存记录不存在时先创建。
CREATE TRIGGER IF NOT EXISTS trg_inventory_transaction_insert
AFTER INSERT ON inventory_transaction
BEGIN
    INSERT INTO inventory(item_id, quantity, safety_stock)
    VALUES (NEW.item_id,
            CASE WHEN NEW.transaction_type='入库' THEN NEW.quantity ELSE 0 END,
            0)
    ON CONFLICT(item_id) DO NOTHING;

    SELECT CASE
      WHEN NEW.transaction_type='出库'
       AND (SELECT quantity FROM inventory WHERE item_id=NEW.item_id) < NEW.quantity
      THEN RAISE(ABORT, '库存不足，不能出库')
    END;

    UPDATE inventory
       SET quantity = quantity + CASE
           WHEN NEW.transaction_type='入库' THEN NEW.quantity
           ELSE -NEW.quantity END
     WHERE item_id=NEW.item_id;
END;

-- 删除流水时反向冲销库存。
CREATE TRIGGER IF NOT EXISTS trg_inventory_transaction_delete
AFTER DELETE ON inventory_transaction
BEGIN
    UPDATE inventory
       SET quantity = quantity - CASE
           WHEN OLD.transaction_type='入库' THEN OLD.quantity
           ELSE -OLD.quantity END
     WHERE item_id=OLD.item_id;
END;

-- 修改流水时先回滚旧影响，再应用新影响；不足时整个语句失败。
CREATE TRIGGER IF NOT EXISTS trg_inventory_transaction_update
AFTER UPDATE OF item_id, transaction_type, quantity ON inventory_transaction
BEGIN
    UPDATE inventory
       SET quantity = quantity - CASE
           WHEN OLD.transaction_type='入库' THEN OLD.quantity
           ELSE -OLD.quantity END
     WHERE item_id=OLD.item_id;

    INSERT INTO inventory(item_id, quantity, safety_stock)
    VALUES (NEW.item_id, 0, 0)
    ON CONFLICT(item_id) DO NOTHING;

    SELECT CASE
      WHEN NEW.transaction_type='出库'
       AND (SELECT quantity FROM inventory WHERE item_id=NEW.item_id) < NEW.quantity
      THEN RAISE(ABORT, '库存不足，不能修改为该出库记录')
    END;

    UPDATE inventory
       SET quantity = quantity + CASE
           WHEN NEW.transaction_type='入库' THEN NEW.quantity
           ELSE -NEW.quantity END
     WHERE item_id=NEW.item_id;
END;

-- 单表视图：通过 INSTEAD OF 触发器实现视图增删改。
CREATE VIEW IF NOT EXISTS v_item_basic AS
SELECT item_id, item_code, item_name, item_type, specification, unit, unit_cost
FROM item;

CREATE TRIGGER IF NOT EXISTS trg_v_item_insert
INSTEAD OF INSERT ON v_item_basic
BEGIN
    INSERT INTO item(item_code,item_name,item_type,specification,unit,unit_cost)
    VALUES(NEW.item_code,NEW.item_name,NEW.item_type,NEW.specification,NEW.unit,COALESCE(NEW.unit_cost,0));
END;

CREATE TRIGGER IF NOT EXISTS trg_v_item_update
INSTEAD OF UPDATE ON v_item_basic
BEGIN
    UPDATE item SET item_code=NEW.item_code, item_name=NEW.item_name,
        item_type=NEW.item_type, specification=NEW.specification,
        unit=NEW.unit, unit_cost=NEW.unit_cost
    WHERE item_id=OLD.item_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_v_item_delete
INSTEAD OF DELETE ON v_item_basic
BEGIN
    DELETE FROM item WHERE item_id=OLD.item_id;
END;

CREATE VIEW IF NOT EXISTS v_order_summary AS
SELECT o.order_id, c.customer_name, o.order_date, o.delivery_date, o.status,
       COALESCE(SUM(d.quantity*d.unit_price),0) AS total_amount
FROM sales_order o
JOIN customer c ON c.customer_id=o.customer_id
LEFT JOIN order_detail d ON d.order_id=o.order_id
GROUP BY o.order_id, c.customer_name, o.order_date, o.delivery_date, o.status;
