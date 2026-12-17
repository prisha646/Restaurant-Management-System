
import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Restaurant Management System",
    page_icon="🍽️",
    layout="wide"
)

# ---------------- DATABASE HELPERS ----------------
def get_db():
    db = st.session_state.get("mydb")
    if db and db.is_connected():
        return db
    return None


def fetch_data(query, params=None):
    db = get_db()
    if not db:
        raise Exception("Please connect your database first.")

    cursor = db.cursor()
    cursor.execute(query, params or ())
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    cursor.close()
    return pd.DataFrame(rows, columns=columns)


def execute_query(query, params=None):
    db = get_db()
    if not db:
        raise Exception("Please connect your database first.")

    cursor = db.cursor()
    cursor.execute(query, params or ())
    db.commit()
    affected = cursor.rowcount
    cursor.close()
    return affected


def connect_database():
    try:
        mydb = mysql.connector.connect(
            host=st.secrets["tidb"]["host"],
            port=int(st.secrets["tidb"]["port"]),
            user=st.secrets["tidb"]["user"],
            password=st.secrets["tidb"]["password"],
            database=st.secrets["tidb"]["database"],
            ssl_ca="/etc/ssl/certs/ca-certificates.crt"
        )

        if mydb.is_connected():
            st.session_state["mydb"] = mydb
            st.sidebar.success("Database Connected Successfully!")
            st.rerun()

    except Exception as e:
        st.sidebar.error(f"Connection Failed: {e}")


# ---------------- HEADER ----------------
st.title("🍽️ Restaurant Management System")
st.subheader("Welcome to Restaurant Admin Dashboard")

# ---------------- SIDEBAR ----------------
st.sidebar.title("🍽️ Restaurant")
st.sidebar.write("Management System")
st.sidebar.markdown("---")

st.sidebar.subheader("Restaurant Portal")
st.sidebar.caption("Manage your restaurant operations.")

st.sidebar.markdown("---")

st.sidebar.subheader("Database Connection")

if st.sidebar.button("Connect Database"):
    connect_database()

if get_db():
    st.sidebar.success("Database Connected")
else:
    st.sidebar.warning("Database Not Connected")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Food Menu",
        "Customers",
        "Orders",
        "Order Details",
        "Payments",
        "Sales Report"
    ]
)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.header("🍽️ Restaurant Dashboard")

    st.markdown("""
    <div style="background-color:#263445;padding:20px;border-radius:12px;">
        <h2 style="color:white;">Welcome to Restaurant Management System</h2>
        <p style="color:#D5DDE5;">
        Manage food menu, customers, orders and payments easily.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if get_db():
        try:
            customers = fetch_data(
                "SELECT COUNT(*) AS total FROM customers"
            ).iloc[0, 0]

            orders = fetch_data(
                "SELECT COUNT(*) AS total FROM orders"
            ).iloc[0, 0]

            revenue = fetch_data(
                "SELECT COALESCE(SUM(amount),0) AS total "
                "FROM payments WHERE payment_status='Paid'"
            ).iloc[0, 0]

            menu_items = fetch_data(
                "SELECT COUNT(*) AS total FROM Menu"
            ).iloc[0, 0]

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Customers", customers)
            col2.metric("Total Orders", orders)
            col3.metric("Total Revenue", f"₹{revenue:,.2f}")
            col4.metric("Menu Items", menu_items)

            st.divider()
            st.subheader("📊 Monthly Sales Analysis")

            df = fetch_data("""
                SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS Month,
                       SUM(p.amount) AS Sales
                FROM payments p
                JOIN orders o ON p.order_id = o.order_id
                WHERE p.payment_status = 'Paid'
                GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
                ORDER BY Month
            """)

            if not df.empty:
                fig = px.bar(
                    df,
                    x="Month",
                    y="Sales",
                    title="Monthly Restaurant Sales",
                    text_auto=True
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No sales data available yet.")

        except Exception as e:
            st.error(f"Dashboard Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- FOOD MENU ----------------
elif page == "Food Menu":

    st.header("🍔 Food Menu Management")

    if get_db():
        try:
            df = fetch_data("SELECT * FROM Menu")
            st.subheader("Available Food Items")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Food Items: {len(df)}")

            st.divider()
            st.subheader("➕ Add New Food Item")

            with st.form("add_food_form"):
                name = st.text_input("Food Item Name")
                category = st.selectbox(
                    "Category",
                    ["Starter", "Main Course", "Snacks", "Dessert", "Beverages"]
                )
                price = st.number_input(
                    "Price (₹)", min_value=1.0, step=10.0
                )
                add = st.form_submit_button("Add Food Item")

                if add:
                    if name.strip():
                        execute_query(
                            "INSERT INTO Menu (item_name, category, price) "
                            "VALUES (%s,%s,%s)",
                            (name, category, price)
                        )
                        st.success("Food Item Added Successfully!")
                        st.rerun()
                    else:
                        st.warning("Enter food item name.")

            st.divider()
            st.subheader("✏️ Update Food Price")

            with st.form("update_food_form"):
                item_id = st.number_input(
                    "Food Item ID", min_value=1, step=1
                )
                new_price = st.number_input(
                    "New Price (₹)", min_value=1.0, step=10.0
                )
                update = st.form_submit_button("Update Price")

                if update:
                    count = execute_query(
                        "UPDATE Menu SET price=%s WHERE item_id=%s",
                        (new_price, item_id)
                    )
                    if count:
                        st.success("Food Price Updated!")
                    else:
                        st.warning("Food Item ID not found.")

            st.divider()
            st.subheader("🗑️ Delete Food Item")

            with st.form("delete_food_form"):
                delete_id = st.number_input(
                    "Food Item ID to Delete", min_value=1, step=1
                )
                delete = st.form_submit_button("Delete Food Item")

                if delete:
                    count = execute_query(
                        "DELETE FROM Menu WHERE item_id=%s",
                        (delete_id,)
                    )
                    if count:
                        st.success("Food Item Deleted!")
                    else:
                        st.warning("Food Item ID not found.")
                    st.rerun()

        except Exception as e:
            st.error(f"Food Menu Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- CUSTOMERS ----------------
elif page == "Customers":

    st.header("👥 Customer Management")

    if get_db():
        try:
            df = fetch_data("SELECT * FROM customers")
            st.subheader("Customer List")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Customers: {len(df)}")

            st.divider()
            st.subheader("➕ Add New Customer")

            with st.form("add_customer_form"):
                name = st.text_input("Customer Name")
                phone = st.text_input("Phone Number")
                address = st.text_area("Address")
                add = st.form_submit_button("Add Customer")

                if add:
                    if name.strip() and phone.strip():
                        execute_query(
                            "INSERT INTO customers "
                            "(customer_name, phone, address) "
                            "VALUES (%s,%s,%s)",
                            (name, phone, address)
                        )
                        st.success("Customer Added Successfully!")
                        st.rerun()
                    else:
                        st.warning("Enter customer name and phone.")

            st.divider()
            st.subheader("✏️ Update Customer Details")

            with st.form("update_customer_form"):
                cid = st.number_input(
                    "Customer ID", min_value=1, step=1
                )
                name = st.text_input("New Customer Name")
                phone = st.text_input("New Phone Number")
                address = st.text_area("New Address")
                update = st.form_submit_button("Update Customer")

                if update:
                    count = execute_query(
                        """UPDATE customers
                        SET customer_name=%s, phone=%s, address=%s
                        WHERE customer_id=%s""",
                        (name, phone, address, cid)
                    )
                    if count:
                        st.success("Customer Updated!")
                    else:
                        st.warning("Customer ID not found.")

            st.divider()
            st.subheader("🗑️ Delete Customer")

            with st.form("delete_customer_form"):
                cid = st.number_input(
                    "Customer ID to Delete", min_value=1, step=1
                )
                delete = st.form_submit_button("Delete Customer")

                if delete:
                    count = execute_query(
                        "DELETE FROM customers WHERE customer_id=%s",
                        (cid,)
                    )
                    if count:
                        st.success("Customer Deleted!")
                    else:
                        st.warning("Customer ID not found.")
                    st.rerun()

        except Exception as e:
            st.error(f"Customer Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- ORDERS ----------------
elif page == "Orders":

    st.header("📦 Order Management")

    if get_db():
        try:
            df = fetch_data("""
                SELECT o.order_id, c.customer_name,
                       o.order_date, o.total_amount, o.order_status
                FROM orders o
                JOIN customers c ON o.customer_id=c.customer_id
                ORDER BY o.order_id DESC
            """)

            st.subheader("All Orders")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Orders: {len(df)}")

            st.divider()
            st.subheader("➕ Add New Order")

            customers = fetch_data(
                "SELECT customer_id, customer_name FROM customers"
            )

            if not customers.empty:
                options = {
                    f"{row.customer_name} (ID: {row.customer_id})":
                    row.customer_id
                    for row in customers.itertuples()
                }

                with st.form("add_order_form"):
                    selected = st.selectbox(
                        "Select Customer", list(options.keys())
                    )
                    amount = st.number_input(
                        "Total Amount (₹)", min_value=0.0, step=50.0
                    )
                    status = st.selectbox(
                        "Order Status",
                        ["Active", "Completed", "Cancelled"]
                    )
                    add = st.form_submit_button("Add Order")

                    if add:
                        if amount > 0:
                            execute_query(
                                """INSERT INTO orders
                                (customer_id,total_amount,order_status)
                                VALUES (%s,%s,%s)""",
                                (options[selected], amount, status)
                            )
                            st.success("Order Added Successfully!")
                            st.rerun()
                        else:
                            st.warning("Enter a valid amount.")
            else:
                st.info("Please add a customer first.")

            st.divider()
            st.subheader("✏️ Update Order Status")

            with st.form("update_order_form"):
                oid = st.number_input(
                    "Order ID", min_value=1, step=1
                )
                status = st.selectbox(
                    "New Status",
                    ["Active", "Completed", "Cancelled"]
                )
                update = st.form_submit_button("Update Status")

                if update:
                    count = execute_query(
                        "UPDATE orders SET order_status=%s WHERE order_id=%s",
                        (status, oid)
                    )
                    if count:
                        st.success("Order Status Updated!")
                    else:
                        st.warning("Order ID not found.")

            st.divider()
            st.subheader("🗑️ Delete Order")

            with st.form("delete_order_form"):
                oid = st.number_input(
                    "Order ID to Delete", min_value=1, step=1
                )
                delete = st.form_submit_button("Delete Order")

                if delete:
                    count = execute_query(
                        "DELETE FROM orders WHERE order_id=%s",
                        (oid,)
                    )
                    if count:
                        st.success("Order Deleted!")
                    else:
                        st.warning("Order ID not found.")
                    st.rerun()

        except Exception as e:
            st.error(f"Orders Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- ORDER DETAILS ----------------
elif page == "Order Details":

    st.header("🧾 Order Details Management")

    if get_db():
        try:
            df = fetch_data("""
                SELECT od.detail_id, od.order_id, m.item_name,
                       od.quantity, od.subtotal
                FROM order_details od
                JOIN Menu m ON od.item_id=m.item_id
                ORDER BY od.detail_id DESC
            """)

            st.subheader("All Order Details")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Order Items: {len(df)}")

            st.divider()
            st.subheader("➕ Add Item to Order")

            orders = fetch_data("SELECT order_id FROM orders")
            menu = fetch_data(
                "SELECT item_id,item_name,price FROM Menu"
            )

            if not orders.empty and not menu.empty:
                order_options = {
                    f"Order ID: {row.order_id}": row.order_id
                    for row in orders.itertuples()
                }
                menu_options = {
                    f"{row.item_name} (₹{row.price})":
                    (row.item_id, row.price)
                    for row in menu.itertuples()
                }

                with st.form("add_order_detail_form"):
                    selected_order = st.selectbox(
                        "Select Order", list(order_options.keys())
                    )
                    selected_item = st.selectbox(
                        "Select Food Item", list(menu_options.keys())
                    )
                    quantity = st.number_input(
                        "Quantity", min_value=1, step=1
                    )
                    add = st.form_submit_button("Add Item")

                    if add:
                        item_id, price = menu_options[selected_item]
                        subtotal = float(price) * quantity
                        oid = order_options[selected_order]

                        execute_query(
                            """INSERT INTO order_details
                            (order_id,item_id,quantity,subtotal)
                            VALUES (%s,%s,%s,%s)""",
                            (oid, item_id, quantity, subtotal)
                        )

                        execute_query(
                            """UPDATE orders SET total_amount=(
                                SELECT COALESCE(SUM(subtotal),0)
                                FROM order_details WHERE order_id=%s
                            ) WHERE order_id=%s""",
                            (oid, oid)
                        )

                        st.success("Item Added to Order!")
                        st.rerun()
            else:
                st.warning("Create an order and add food items first.")

            st.divider()
            st.subheader("✏️ Update Item Quantity")

            with st.form("update_order_detail_form"):
                did = st.number_input(
                    "Detail ID", min_value=1, step=1
                )
                quantity = st.number_input(
                    "New Quantity", min_value=1, step=1
                )
                update = st.form_submit_button("Update Quantity")

                if update:
                    df_item = fetch_data(
                        "SELECT order_id,item_id FROM order_details "
                        "WHERE detail_id=%s",
                        (did,)
                    )

                    if not df_item.empty:
                        oid = int(df_item.iloc[0]["order_id"])
                        iid = int(df_item.iloc[0]["item_id"])

                        price_df = fetch_data(
                            "SELECT price FROM Menu WHERE item_id=%s",
                            (iid,)
                        )
                        price = float(price_df.iloc[0]["price"])

                        execute_query(
                            """UPDATE order_details
                            SET quantity=%s, subtotal=%s
                            WHERE detail_id=%s""",
                            (quantity, price * quantity, did)
                        )

                        execute_query(
                            """UPDATE orders SET total_amount=(
                                SELECT COALESCE(SUM(subtotal),0)
                                FROM order_details WHERE order_id=%s
                            ) WHERE order_id=%s""",
                            (oid, oid)
                        )

                        st.success("Quantity Updated!")
                        st.rerun()
                    else:
                        st.warning("Detail ID not found.")

            st.divider()
            st.subheader("🗑️ Delete Order Detail")

            with st.form("delete_order_detail_form"):
                did = st.number_input(
                    "Detail ID to Delete", min_value=1, step=1
                )
                delete = st.form_submit_button("Delete Item")

                if delete:
                    detail = fetch_data(
                        "SELECT order_id FROM order_details WHERE detail_id=%s",
                        (did,)
                    )

                    if not detail.empty:
                        oid = int(detail.iloc[0]["order_id"])

                        execute_query(
                            "DELETE FROM order_details WHERE detail_id=%s",
                            (did,)
                        )

                        execute_query(
                            """UPDATE orders SET total_amount=(
                                SELECT COALESCE(SUM(subtotal),0)
                                FROM order_details WHERE order_id=%s
                            ) WHERE order_id=%s""",
                            (oid, oid)
                        )

                        st.success("Item Deleted and Order Total Updated!")
                        st.rerun()
                    else:
                        st.warning("Detail ID not found.")

        except Exception as e:
            st.error(f"Order Details Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- PAYMENTS ----------------
elif page == "Payments":

    st.header("💳 Payment Management")

    if get_db():
        try:
            df = fetch_data("""
                SELECT p.payment_id, p.order_id, c.customer_name,
                       p.amount, p.payment_method, p.payment_status
                FROM payments p
                JOIN orders o ON p.order_id=o.order_id
                JOIN customers c ON o.customer_id=c.customer_id
                ORDER BY p.payment_id DESC
            """)

            st.subheader("All Payments")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Payments: {len(df)}")

            st.divider()
            st.subheader("➕ Add New Payment")

            orders = fetch_data(
                "SELECT order_id,total_amount FROM orders"
            )

            if not orders.empty:
                options = {
                    f"Order ID: {row.order_id} (₹{row.total_amount})":
                    row.order_id
                    for row in orders.itertuples()
                }

                with st.form("add_payment_form"):
                    selected = st.selectbox(
                        "Select Order", list(options.keys())
                    )
                    amount = st.number_input(
                        "Payment Amount (₹)", min_value=0.0, step=50.0
                    )
                    method = st.selectbox(
                        "Payment Method",
                        ["Cash", "UPI", "Card", "Net Banking"]
                    )
                    status = st.selectbox(
                        "Payment Status", ["Pending", "Paid", "Failed"]
                    )
                    add = st.form_submit_button("Add Payment")

                    if add:
                        if amount > 0:
                            execute_query(
                                """INSERT INTO payments
                                (order_id,amount,payment_method,payment_status)
                                VALUES (%s,%s,%s,%s)""",
                                (options[selected], amount, method, status)
                            )
                            st.success("Payment Added Successfully!")
                            st.rerun()
                        else:
                            st.warning("Enter a valid amount.")
            else:
                st.info("Please create an order first.")

            st.divider()
            st.subheader("✏️ Update Payment Status")

            with st.form("update_payment_form"):
                pid = st.number_input(
                    "Payment ID", min_value=1, step=1
                )
                status = st.selectbox(
                    "New Payment Status", ["Pending", "Paid", "Failed"]
                )
                update = st.form_submit_button("Update Payment")

                if update:
                    count = execute_query(
                        "UPDATE payments SET payment_status=%s "
                        "WHERE payment_id=%s",
                        (status, pid)
                    )
                    if count:
                        st.success("Payment Status Updated!")
                    else:
                        st.warning("Payment ID not found.")

            st.divider()
            st.subheader("🗑️ Delete Payment")

            with st.form("delete_payment_form"):
                pid = st.number_input(
                    "Payment ID to Delete", min_value=1, step=1
                )
                delete = st.form_submit_button("Delete Payment")

                if delete:
                    count = execute_query(
                        "DELETE FROM payments WHERE payment_id=%s",
                        (pid,)
                    )
                    if count:
                        st.success("Payment Deleted!")
                    else:
                        st.warning("Payment ID not found.")
                    st.rerun()

        except Exception as e:
            st.error(f"Payments Error: {e}")
    else:
        st.warning("Please connect your database first.")


# ---------------- SALES REPORT ----------------
elif page == "Sales Report":

    st.header("📊 Sales Report")
    st.write("Restaurant Sales and Revenue Analysis")

    if get_db():
        try:
            revenue = fetch_data("""
                SELECT COALESCE(SUM(amount),0) AS total
                FROM payments WHERE payment_status='Paid'
            """).iloc[0, 0]

            payments = fetch_data("""
                SELECT COUNT(*) AS total
                FROM payments WHERE payment_status='Paid'
            """).iloc[0, 0]

            orders = fetch_data(
                "SELECT COUNT(*) AS total FROM orders"
            ).iloc[0, 0]

            col1, col2, col3 = st.columns(3)
            col1.metric("💰 Total Revenue", f"₹{revenue}")
            col2.metric("💳 Successful Payments", payments)
            col3.metric("📦 Total Orders", orders)

            st.divider()
            st.subheader("📈 Monthly Sales")

            monthly = fetch_data("""
                SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS Month,
                       SUM(p.amount) AS Sales
                FROM payments p
                JOIN orders o ON p.order_id=o.order_id
                WHERE p.payment_status='Paid'
                GROUP BY DATE_FORMAT(o.order_date,'%Y-%m')
                ORDER BY Month
            """)

            if not monthly.empty:
                fig = px.bar(
                    monthly, x="Month", y="Sales",
                    title="Monthly Revenue"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No monthly sales data available.")

            st.divider()
            st.subheader("💳 Payment Method Analysis")

            methods = fetch_data("""
                SELECT payment_method, SUM(amount) AS Amount
                FROM payments
                WHERE payment_status='Paid'
                GROUP BY payment_method
            """)

            if not methods.empty:
                fig = px.pie(
                    methods,
                    names="payment_method",
                    values="Amount",
                    title="Revenue by Payment Method"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No payment method data available.")

            st.divider()
            st.subheader("📦 Order Status Analysis")

            status = fetch_data("""
                SELECT order_status, COUNT(*) AS Total
                FROM orders GROUP BY order_status
            """)

            if not status.empty:
                fig = px.bar(
                    status,
                    x="order_status",
                    y="Total",
                    title="Orders by Status"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No order status data available.")

        except Exception as e:
            st.error(f"Sales Report Error: {e}")
    else:
        st.warning("Please connect your database first.")
