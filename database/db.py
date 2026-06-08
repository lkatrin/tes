import pymysql
from pymysql.cursors import DictCursor

DB = dict(host='localhost', user='root', password='', port=3306, database='shoes', cursorclass=DictCursor)


def _q(sql, params=(), fetch='all', commit=False):
    with pymysql.connect(**DB) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            if commit:
                conn.commit()
                return None
            return cur.fetchone() if fetch == 'one' else cur.fetchall()


def login_user(login, password):
    return _q("SELECT * FROM users WHERE login=%s AND password=%s", (login, password), fetch='one')


def all_products(supplier_id=None, search=None, sort=None):
    q = ("SELECT p.id, p.name, c.name AS category, p.description,"
         " m.name AS manufacturer, s.name AS supplier,"
         " p.price, p.unit, p.quantity, p.discount, p.image"
         " FROM products p"
         " JOIN categories c ON p.category_id=c.id"
         " JOIN manufacturers m ON p.manufacture_id=m.id"
         " JOIN suppliers s ON p.supplier_id=s.id WHERE 1=1")
    params = []
    if supplier_id:
        q += " AND p.supplier_id=%s"
        params.append(supplier_id)
    if search:
        like = f"%{search}%"
        q += " AND (p.name LIKE %s OR p.description LIKE %s OR m.name LIKE %s OR s.name LIKE %s)"
        params.extend([like, like, like, like])
    if sort == "asc":
        q += " ORDER BY p.quantity ASC"
    elif sort == "desc":
        q += " ORDER BY p.quantity DESC"
    return _q(q, params)


def all_categories():
    return _q("SELECT id, name FROM categories")

def all_manufacturers():
    return _q("SELECT id, name FROM manufacturers")

def all_suppliers():
    return _q("SELECT id, name FROM suppliers")

def all_orders():
    return _q("SELECT id, article, status, address, order_date, delivery_date FROM orders")

def product_in_order(product_id):
    return _q("SELECT id FROM order_items WHERE product_id=%s", (product_id,), fetch='one') is not None

def add_product(name, cat_id, desc, man_id, sup_id, price, unit, qty, discount, image):
    _q("INSERT INTO products(name,category_id,description,manufacture_id,supplier_id,price,unit,quantity,discount,image)"
       " VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
       (name, cat_id, desc, man_id, sup_id, price, unit, qty, discount, image), commit=True)

def update_product(pid, name, cat_id, desc, man_id, sup_id, price, unit, qty, discount, image):
    _q("UPDATE products SET name=%s,category_id=%s,description=%s,manufacture_id=%s,"
       "supplier_id=%s,price=%s,unit=%s,quantity=%s,discount=%s,image=%s WHERE id=%s",
       (name, cat_id, desc, man_id, sup_id, price, unit, qty, discount, image, pid), commit=True)

def delete_product(pid):
    _q("DELETE FROM products WHERE id=%s", (pid,), commit=True)