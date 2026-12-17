import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Restaurant Management System",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Restaurant Management System")
st.subheader("Welcome to Restaurant Admin Dashboard")

st.success("Streamlit is working successfully!")

import streamlit as st

st.set_page_config(
    page_title="Restaurant Management System",
    page_icon="🍽️",
    layout="wide"
)

# Sidebar
st.sidebar.title("🍽️ Restaurant")
st.sidebar.write("Management System")
st.sidebar.markdown("---")

st.sidebar.subheader("🍽️ Restaurant Portal")
st.sidebar.caption("Manage your restaurant operations in one place.")

st.sidebar.markdown("---")
st.sidebar.info("📌 Use the navigation menu to access different sections.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Food Menu", "Customers", "Orders", "Order Details", "Payments", "Sales Report"]
)


# Dashboard
if page == "Dashboard":

    st.title("🍽️ Restaurant Management Dashboard")
    st.markdown(
        """
        <div style="background-color:#263445;padding:20px;border-radius:12px;">
            <h2 style="color:white;">Welcome to Restaurant Management System</h2>
            <p style="color:#D5DDE5;">
                Manage your food menu, customers, orders and payments easily.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")
    st.write("Welcome to Restaurant Management System")
    st.divider()

    if "mydb" in st.session_state:
        try:
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("SELECT COUNT(*) FROM customers")
            total_customers = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]

            cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders")
            total_revenue = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Menu")
            total_menu_items = cursor.fetchone()[0]

            cursor.close()

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Customers", total_customers)
            col2.metric("Total Orders", total_orders)
            col3.metric("Total Revenue", f"₹{total_revenue:,.2f}")
            col4.metric("Menu Items", total_menu_items)

        except Exception as e:
            st.error(f"Dashboard Error: {e}")

    else:
        st.warning("Please connect your MySQL database first.")

    st.subheader("Restaurant Overview")
    st.info("Your restaurant dashboard is ready!")

    st.divider()

    st.subheader("📊 Monthly Sales Analysis")

    if "mydb" in st.session_state:
        try:
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT
                    DATE_FORMAT(order_date, '%Y-%m') AS Month,
                    SUM(total_amount) AS Sales
                FROM orders
                WHERE order_status = 'Active'
                GROUP BY DATE_FORMAT(order_date, '%Y-%m')
                ORDER BY Month
            """)

            sales_data = cursor.fetchall()
            cursor.close()

            if sales_data:
                df = pd.DataFrame(
                    sales_data,
                    columns=["Month", "Sales"]
                )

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
            st.error(f"Sales Chart Error: {e}")



elif page == "Food Menu":

    st.title("🍔 Food Menu Management")
    st.write("View all available food items")

    if "mydb" in st.session_state:
        try:
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("SELECT * FROM Menu")

            menu_data = cursor.fetchall()

            columns = [col[0] for col in cursor.description]

            cursor.close()

            df = pd.DataFrame(menu_data, columns=columns)

            st.subheader("Available Food Items")
            st.dataframe(df, use_container_width=True)

            st.success(f"Total Food Items: {len(df)}")

            st.divider()
            st.subheader("➕ Add New Food Item")

            with st.form("add_food_form"):
                item_name = st.text_input("Food Item Name")
                category = st.selectbox(
                    "Category",
                    ["Starter", "Main Course", "Snacks", "Dessert", "Beverages"]
                )
                price = st.number_input(
                    "Price (₹)",
                    min_value=1.0,
                    step=10.0
                )

                submit = st.form_submit_button("Add Food Item")

                if submit:
                    if item_name.strip():
                        try:
                            add_cursor = st.session_state["mydb"].cursor()

                            add_cursor.execute(
                                "INSERT INTO Menu (item_name, category, price) VALUES (%s, %s, %s)",
                                (item_name, category, price)
                            )

                            st.session_state["mydb"].commit()
                            add_cursor.close()

                            st.success("Food Item Added Successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Error: {e}")
                    else:
                        st.warning("Please enter food item name.")

            st.divider()
            st.subheader("✏️ Update Food Price")

            with st.form("update_food_form"):
                update_item_id = st.number_input(
                    "Enter Food Item ID",
                    min_value=1,
                    step=1
                )

                new_price = st.number_input(
                    "Enter New Price (₹)",
                    min_value=1.0,
                    step=10.0
                )

                update_button = st.form_submit_button("Update Price")

                if update_button:
                    try:
                        update_cursor = st.session_state["mydb"].cursor()

                        update_cursor.execute(
                            "UPDATE Menu SET price = %s WHERE item_id = %s",
                            (new_price, update_item_id)
                        )

                        st.session_state["mydb"].commit()

                        if update_cursor.rowcount > 0:
                            st.success("Food Price Updated Successfully!")
                        else:
                            st.warning("Food Item ID not found.")

                        update_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.error(f"Error: {e}")
            
            st.divider()
            st.subheader("🗑️ Delete Food Item")

            with st.form("delete_food_form"):
                delete_item_id = st.number_input(
                    "Enter Food Item ID to Delete",
                    min_value=1,
                    step=1
                )

                delete_button = st.form_submit_button("Delete Food Item")

                if delete_button:
                    try:
                        delete_cursor = st.session_state["mydb"].cursor()

                        delete_cursor.execute(
                            "DELETE FROM Menu WHERE item_id = %s",
                            (delete_item_id,)
                        )

                        st.session_state["mydb"].commit()

                        if delete_cursor.rowcount > 0:
                            st.success("Food Item Deleted Successfully!")
                        else:
                            st.warning("Food Item ID not found.")

                        delete_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.session_state["mydb"].rollback()
                        st.error(f"Error: {e}")
            



        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")



elif page == "Customers":

    st.title("👥 Customer Management")
    st.write("Manage all restaurant customers")

    if "mydb" in st.session_state:
        try:
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("SELECT * FROM customers")
            customer_data = cursor.fetchall()

            columns = [col[0] for col in cursor.description]

            cursor.close()

            df = pd.DataFrame(customer_data, columns=columns)

            st.subheader("Customer List")
            st.dataframe(df, use_container_width=True)

            st.success(f"Total Customers: {len(df)}")
            st.divider()
            st.subheader("➕ Add New Customer")

            with st.form("add_customer_form"):
                customer_name = st.text_input("Customer Name")
                phone = st.text_input("Phone Number")
                address = st.text_area("Address")

                add_customer = st.form_submit_button("Add Customer")

                if add_customer:
                    if customer_name and phone:
                        try:
                            add_cursor = st.session_state["mydb"].cursor()

                            add_cursor.execute(
                                "INSERT INTO customers (customer_name, phone, address) VALUES (%s, %s, %s)",
                                (customer_name, phone, address)
                            )

                            st.session_state["mydb"].commit()
                            add_cursor.close()

                            st.success("Customer Added Successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Error: {e}")
                    else:
                        st.warning("Please enter customer name and phone number.")
            st.divider()
            st.subheader("✏️ Update Customer Details")

            with st.form("update_customer_form"):
                update_customer_id = st.number_input(
                    "Customer ID",
                    min_value=1,
                    step=1
                )

                new_name = st.text_input("New Customer Name")
                new_phone = st.text_input("New Phone Number")
                new_address = st.text_area("New Address")

                update_customer = st.form_submit_button("Update Customer")

                if update_customer:
                    try:
                        update_cursor = st.session_state["mydb"].cursor()

                        update_cursor.execute(
                            """UPDATE customers
                            SET customer_name = %s, phone = %s, address = %s
                            WHERE customer_id = %s""",
                            (new_name, new_phone, new_address, update_customer_id)
                        )

                        st.session_state["mydb"].commit()

                        if update_cursor.rowcount > 0:
                            st.success("Customer Updated Successfully!")
                        else:
                            st.warning("Customer ID not found.")

                        update_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.error(f"Error: {e}")
            st.divider()
            st.subheader("🗑️ Delete Customer")

            with st.form("delete_customer_form"):
                delete_customer_id = st.number_input(
                    "Enter Customer ID to Delete",
                    min_value=1,
                    step=1
                )

                delete_customer = st.form_submit_button("Delete Customer")

                if delete_customer:
                    try:
                        delete_cursor = st.session_state["mydb"].cursor()

                        delete_cursor.execute(
                            "DELETE FROM customers WHERE customer_id = %s",
                            (delete_customer_id,)
                        )

                        st.session_state["mydb"].commit()

                        if delete_cursor.rowcount > 0:
                            st.success("Customer Deleted Successfully!")
                        else:
                            st.warning("Customer ID not found.")

                        delete_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.session_state["mydb"].rollback()
                        st.error(f"Error: {e}")            

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")



elif page == "Orders":

    st.title("📦 Order Management")
    st.write("Manage all restaurant orders")

    if "mydb" in st.session_state:
        try:
            # VIEW ALL ORDERS
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT
                    o.order_id,
                    c.customer_name,
                    o.order_date,
                    o.total_amount,
                    o.order_status
                FROM orders o
                JOIN customers c
                ON o.customer_id = c.customer_id
                ORDER BY o.order_id DESC
            """)

            order_data = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            cursor.close()

            df = pd.DataFrame(order_data, columns=columns)

            st.subheader("📋 All Orders")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Orders: {len(df)}")

            # ADD NEW ORDER
            st.divider()
            st.subheader("➕ Add New Order")

            customer_cursor = st.session_state["mydb"].cursor()
            customer_cursor.execute(
                "SELECT customer_id, customer_name FROM customers"
            )
            customers = customer_cursor.fetchall()
            customer_cursor.close()

            if customers:
                customer_options = {
                    f"{name} (ID: {cid})": cid
                    for cid, name in customers
                }

                with st.form("add_order_form"):
                    selected_customer = st.selectbox(
                        "Select Customer",
                        list(customer_options.keys())
                    )

                    total_amount = st.number_input(
                        "Total Amount (₹)",
                        min_value=0.0,
                        step=50.0
                    )

                    order_status = st.selectbox(
                        "Order Status",
                        ["Active", "Completed", "Cancelled"]
                    )

                    add_order = st.form_submit_button("Add Order")

                    if add_order:
                        if total_amount > 0:
                            add_cursor = st.session_state["mydb"].cursor()

                            add_cursor.execute(
                                """INSERT INTO orders
                                (customer_id, total_amount, order_status)
                                VALUES (%s, %s, %s)""",
                                (
                                    customer_options[selected_customer],
                                    total_amount,
                                    order_status
                                )
                            )

                            st.session_state["mydb"].commit()
                            add_cursor.close()

                            st.success("Order Added Successfully!")
                            st.rerun()
                        else:
                            st.warning("Please enter a valid amount.")

            else:
                st.warning("Please add a customer first.")

            # UPDATE ORDER STATUS
            st.divider()
            st.subheader("✏️ Update Order Status")

            with st.form("update_order_form"):
                update_order_id = st.number_input(
                    "Enter Order ID",
                    min_value=1,
                    step=1
                )

                new_status = st.selectbox(
                    "Select New Status",
                    ["Active", "Completed", "Cancelled"]
                )

                update_order = st.form_submit_button("Update Status")

                if update_order:
                    update_cursor = st.session_state["mydb"].cursor()

                    update_cursor.execute(
                        """UPDATE orders
                        SET order_status = %s
                        WHERE order_id = %s""",
                        (new_status, update_order_id)
                    )

                    st.session_state["mydb"].commit()

                    if update_cursor.rowcount > 0:
                        st.success("Order Status Updated!")
                    else:
                        st.warning("Order ID not found.")

                    update_cursor.close()
                    st.rerun()

            # DELETE ORDER
            st.divider()
            st.subheader("🗑️ Delete Order")

            with st.form("delete_order_form"):
                delete_order_id = st.number_input(
                    "Enter Order ID to Delete",
                    min_value=1,
                    step=1
                )

                delete_order = st.form_submit_button("Delete Order")

                if delete_order:
                    try:
                        delete_cursor = st.session_state["mydb"].cursor()

                        delete_cursor.execute(
                            "DELETE FROM orders WHERE order_id = %s",
                            (delete_order_id,)
                        )

                        st.session_state["mydb"].commit()

                        if delete_cursor.rowcount > 0:
                            st.success("Order Deleted Successfully!")
                        else:
                            st.warning("Order ID not found.")

                        delete_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.session_state["mydb"].rollback()
                        st.error(f"Cannot delete this order: {e}")

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")


elif page == "Order Details":

    st.title("🧾 Order Details Management")
    st.write("Manage food items in customer orders")

    if "mydb" in st.session_state:
        try:
            # VIEW ORDER DETAILS
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT
                    od.detail_id,
                    od.order_id,
                    m.item_name,
                    od.quantity,
                    od.subtotal
                FROM order_details od
                JOIN Menu m ON od.item_id = m.item_id
                ORDER BY od.detail_id DESC
            """)

            details_data = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            cursor.close()

            df = pd.DataFrame(details_data, columns=columns)

            st.subheader("📋 All Order Details")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Order Items: {len(df)}")

            # ADD ITEM TO ORDER
            st.divider()
            st.subheader("➕ Add Item to Order")

            order_cursor = st.session_state["mydb"].cursor()
            order_cursor.execute("SELECT order_id FROM orders")
            orders = order_cursor.fetchall()
            order_cursor.close()

            menu_cursor = st.session_state["mydb"].cursor()
            menu_cursor.execute("SELECT item_id, item_name, price FROM Menu")
            menu_items = menu_cursor.fetchall()
            menu_cursor.close()

            if orders and menu_items:

                order_options = {
                    f"Order ID: {row[0]}": row[0]
                    for row in orders
                }

                menu_options = {
                    f"{name} (₹{price})": (item_id, price)
                    for item_id, name, price in menu_items
                }

                with st.form("add_order_detail_form"):

                    selected_order = st.selectbox(
                        "Select Order",
                        list(order_options.keys())
                    )

                    selected_item = st.selectbox(
                        "Select Food Item",
                        list(menu_options.keys())
                    )

                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        step=1
                    )

                    add_detail = st.form_submit_button("Add Item")

                    if add_detail:
                        item_id, price = menu_options[selected_item]
                        subtotal = float(price) * quantity

                        add_cursor = st.session_state["mydb"].cursor()

                        add_cursor.execute(
                            """INSERT INTO order_details
                            (order_id, item_id, quantity, subtotal)
                            VALUES (%s, %s, %s, %s)""",
                            (
                                order_options[selected_order],
                                item_id,
                                quantity,
                                subtotal
                            )
                        )

                        st.session_state["mydb"].commit()
                        add_cursor.close()

                        st.success("Item Added to Order!")
                        st.rerun()

            else:
                st.warning("Please create an order and add food items first.")

            # UPDATE QUANTITY
            st.divider()
            st.subheader("✏️ Update Item Quantity")

            with st.form("update_order_detail_form"):

                detail_id = st.number_input(
                    "Enter Detail ID",
                    min_value=1,
                    step=1
                )

                new_quantity = st.number_input(
                    "New Quantity",
                    min_value=1,
                    step=1
                )

                update_detail = st.form_submit_button("Update Quantity")

                if update_detail:
                    update_cursor = st.session_state["mydb"].cursor()

                    update_cursor.execute(
                        """UPDATE order_details od
                        JOIN Menu m ON od.item_id = m.item_id
                        SET od.quantity = %s,
                            od.subtotal = m.price * %s
                        WHERE od.detail_id = %s""",
                        (new_quantity, new_quantity, detail_id)
                    )

                    st.session_state["mydb"].commit()
                    total_cursor = st.session_state["mydb"].cursor()

                    total_cursor.execute(
                        """
                        UPDATE orders
                        SET total_amount = (
                            SELECT COALESCE(SUM(subtotal), 0)
                            FROM order_details
                            WHERE order_id = orders.order_id
                        )
                        WHERE order_id = (
                            SELECT order_id
                            FROM order_details
                            WHERE detail_id = %s
                        )
                        """,
                        (detail_id,)
                    )

                    st.session_state["mydb"].commit()
                    total_cursor.close()

                    if update_cursor.rowcount > 0:
                        st.success("Quantity Updated Successfully!")
                    else:
                        st.warning("Detail ID not found.")

                    update_cursor.close()
                    st.rerun()

            # DELETE ORDER DETAIL
            st.divider()
            st.subheader("🗑️ Delete Order Detail")

            with st.form("delete_order_detail_form"):

                delete_detail_id = st.number_input(
                    "Enter Detail ID to Delete",
                    min_value=1,
                    step=1
                )

                delete_detail = st.form_submit_button("Delete Item")

                if delete_detail:
                    try:
                        delete_cursor = st.session_state["mydb"].cursor()

                        delete_cursor.execute(
                            "SELECT order_id FROM order_details WHERE detail_id = %s",
                            (delete_detail_id,)
                        )

                        result = delete_cursor.fetchone()

                        if result:
                            order_id = result[0]

                            delete_cursor.execute(
                                "DELETE FROM order_details WHERE detail_id = %s",
                                (delete_detail_id,)
                            )

                            delete_cursor.execute(
                                """
                                UPDATE orders
                                SET total_amount = (
                                    SELECT COALESCE(SUM(subtotal), 0)
                                    FROM order_details
                                    WHERE order_id = %s
                                )
                                WHERE order_id = %s
                                """,
                                (order_id, order_id)
                            )

                            st.session_state["mydb"].commit()
                            st.success("Item Deleted and Order Total Updated!")

                        else:
                            st.warning("Detail ID not found.")

                        delete_cursor.close()
                        st.rerun()

                    except Exception as e:
                        st.session_state["mydb"].rollback()
                        st.error(f"Error: {e}")
                    total_cursor = st.session_state["mydb"].cursor()

                    total_cursor.execute(
                        """
                        UPDATE orders
                        SET total_amount = (
                            SELECT COALESCE(SUM(subtotal), 0)
                            FROM order_details
                            WHERE order_id = %s
                        )
                        WHERE order_id = %s
                        """,
                        (
                            order_options[selected_order],
                            order_options[selected_order]
                        )
                    )

                    st.session_state["mydb"].commit()
                    total_cursor.close()

                    if delete_cursor.rowcount > 0:
                        st.success("Order Detail Deleted Successfully!")
                    else:
                        st.warning("Detail ID not found.")

                    delete_cursor.close()
                    st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")


elif page == "Payments":

    st.title("💳 Payment Management")
    st.write("Manage all restaurant payments")

    if "mydb" in st.session_state:
        try:
            # VIEW ALL PAYMENTS
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT
                    p.payment_id,
                    p.order_id,
                    c.customer_name,
                    p.amount,
                    p.payment_method,
                    p.payment_status
                FROM payments p
                JOIN orders o ON p.order_id = o.order_id
                JOIN customers c ON o.customer_id = c.customer_id
                ORDER BY p.payment_id DESC
            """)

            payment_data = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            cursor.close()

            df = pd.DataFrame(payment_data, columns=columns)

            st.subheader("📋 All Payments")
            st.dataframe(df, use_container_width=True)
            st.success(f"Total Payments: {len(df)}")

            # ADD NEW PAYMENT
            st.divider()
            st.subheader("➕ Add New Payment")

            order_cursor = st.session_state["mydb"].cursor()
            order_cursor.execute(
                "SELECT order_id, total_amount FROM orders"
            )
            orders = order_cursor.fetchall()
            order_cursor.close()

            if orders:
                order_options = {
                    f"Order ID: {oid} (₹{amount})": oid
                    for oid, amount in orders
                }

                with st.form("add_payment_form"):

                    selected_order = st.selectbox(
                        "Select Order",
                        list(order_options.keys())
                    )

                    amount = st.number_input(
                        "Payment Amount (₹)",
                        min_value=0.0,
                        step=50.0
                    )

                    payment_method = st.selectbox(
                        "Payment Method",
                        ["Cash", "UPI", "Card", "Net Banking"]
                    )

                    payment_status = st.selectbox(
                        "Payment Status",
                        ["Pending", "Paid", "Failed"]
                    )

                    add_payment = st.form_submit_button("Add Payment")

                    if add_payment:
                        if amount > 0:
                            add_cursor = st.session_state["mydb"].cursor()

                            add_cursor.execute(
                                """INSERT INTO payments
                                (order_id, amount, payment_method, payment_status)
                                VALUES (%s, %s, %s, %s)""",
                                (
                                    order_options[selected_order],
                                    amount,
                                    payment_method,
                                    payment_status
                                )
                            )

                            st.session_state["mydb"].commit()
                            add_cursor.close()

                            st.success("Payment Added Successfully!")
                            st.rerun()
                        else:
                            st.warning("Please enter a valid amount.")

            else:
                st.warning("Please create an order first.")

            # UPDATE PAYMENT STATUS
            st.divider()
            st.subheader("✏️ Update Payment Status")

            with st.form("update_payment_form"):

                update_payment_id = st.number_input(
                    "Enter Payment ID",
                    min_value=1,
                    step=1
                )

                new_payment_status = st.selectbox(
                    "Select New Status",
                    ["Pending", "Paid", "Failed"]
                )

                update_payment = st.form_submit_button("Update Payment")

                if update_payment:
                    update_cursor = st.session_state["mydb"].cursor()

                    update_cursor.execute(
                        """UPDATE payments
                        SET payment_status = %s
                        WHERE payment_id = %s""",
                        (new_payment_status, update_payment_id)
                    )

                    st.session_state["mydb"].commit()

                    if update_cursor.rowcount > 0:
                        st.success("Payment Status Updated!")
                    else:
                        st.warning("Payment ID not found.")

                    update_cursor.close()
                    st.rerun()

            # DELETE PAYMENT
            st.divider()
            st.subheader("🗑️ Delete Payment")

            with st.form("delete_payment_form"):

                delete_payment_id = st.number_input(
                    "Enter Payment ID to Delete",
                    min_value=1,
                    step=1
                )

                delete_payment = st.form_submit_button("Delete Payment")

                if delete_payment:
                    delete_cursor = st.session_state["mydb"].cursor()

                    delete_cursor.execute(
                        "DELETE FROM payments WHERE payment_id = %s",
                        (delete_payment_id,)
                    )

                    st.session_state["mydb"].commit()

                    if delete_cursor.rowcount > 0:
                        st.success("Payment Deleted Successfully!")
                    else:
                        st.warning("Payment ID not found.")

                    delete_cursor.close()
                    st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")



elif page == "Sales Report":

    st.title("📊 Sales Report")
    st.write("Restaurant Sales and Revenue Analysis")

    if "mydb" in st.session_state:
        try:
            # TOTAL REVENUE
            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM payments
                WHERE payment_status = 'Paid'
            """)
            total_revenue = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM payments
                WHERE payment_status = 'Paid'
            """)
            total_payments = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM orders
            """)
            total_orders = cursor.fetchone()[0]

            cursor.close()

            col1, col2, col3 = st.columns(3)

            col1.metric("💰 Total Revenue", f"₹{total_revenue}")
            col2.metric("💳 Successful Payments", total_payments)
            col3.metric("📦 Total Orders", total_orders)

            # MONTHLY SALES
            st.divider()
            st.subheader("📈 Monthly Sales")

            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT
                    DATE_FORMAT(o.order_date, '%Y-%m') AS Month,
                    SUM(p.amount) AS Sales
                FROM payments p
                JOIN orders o ON p.order_id = o.order_id
                WHERE p.payment_status = 'Paid'
                GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
                ORDER BY Month
            """)

            monthly_data = cursor.fetchall()
            cursor.close()

            monthly_df = pd.DataFrame(
                monthly_data,
                columns=["Month", "Sales"]
            )

            if not monthly_df.empty:
                fig = px.bar(
                    monthly_df,
                    x="Month",
                    y="Sales",
                    title="Monthly Revenue"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No monthly sales data available.")

            # PAYMENT METHOD ANALYSIS
            st.divider()
            st.subheader("💳 Payment Method Analysis")

            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT payment_method, SUM(amount)
                FROM payments
                WHERE payment_status = 'Paid'
                GROUP BY payment_method
            """)

            method_data = cursor.fetchall()
            cursor.close()

            method_df = pd.DataFrame(
                method_data,
                columns=["Payment Method", "Amount"]
            )

            if not method_df.empty:
                fig = px.pie(
                    method_df,
                    names="Payment Method",
                    values="Amount",
                    title="Revenue by Payment Method"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No payment method data available.")

            # ORDER STATUS ANALYSIS
            st.divider()
            st.subheader("📦 Order Status Analysis")

            cursor = st.session_state["mydb"].cursor()

            cursor.execute("""
                SELECT order_status, COUNT(*)
                FROM orders
                GROUP BY order_status
            """)

            status_data = cursor.fetchall()
            cursor.close()

            status_df = pd.DataFrame(
                status_data,
                columns=["Order Status", "Total Orders"]
            )

            if not status_df.empty:
                fig = px.bar(
                    status_df,
                    x="Order Status",
                    y="Total Orders",
                    title="Orders by Status"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No order status data available.")

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Please connect your database first.")



# MySQL Database Connection

st.sidebar.subheader("Database Connection")

db_password = st.sidebar.text_input(
    "MySQL Password",
    type="password"
)

if st.sidebar.button("Connect Database"):
    try:
        mydb = mysql.connector.connect(
          host=st.secrets["tidb"]["host"],
          port=st.secrets["tidb"]["port"],
          user=st.secrets["tidb"]["user"],
          password=st.secrets["tidb"]["password"],
          database=st.secrets["tidb"]["database"],
          ssl_verify_cert=True,
          ssl_verify_identity=True
       )

        if mydb.is_connected():
            st.session_state["mydb"] = mydb
            st.sidebar.success("Database Connected Successfully!")

    except mysql.connector.Error as e:
        st.sidebar.error(f"Connection Failed: {e}")

