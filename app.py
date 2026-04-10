import streamlit as st
import mysql.connector
import pandas as pd

# DB Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Divy@231",   
    database="finplay"
)
cursor = conn.cursor()

# Page Config
st.set_page_config(page_title="FinPlay System", layout="centered")

# Title
st.title("🎓 FinPlay Management System")
st.markdown("Manage Users, Courses & Payments easily 🚀")

# ---------------- ADD USER ----------------
st.subheader("➕ Add User")

col1, col2 = st.columns(2)

with col1:
    name = st.text_input("Enter Name")

with col2:
    email = st.text_input("Enter Email")

password = st.text_input("Enter Password", type="password")

if st.button("Add User"):
    if not name.strip() or not email.strip() or not password:
        st.error("⚠ All fields are required")
    elif not name.isalpha():
        st.error("⚠ Name must contain only alphabets")
    else:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        conn.commit()
        st.success("✅ User added successfully!")

# ---------------- VIEW USERS ----------------
st.subheader("📊 View Users")

if st.button("Show Users"):
    cursor.execute("SELECT * FROM users")
    data = cursor.fetchall()

    columns = [col[0] for col in cursor.description]
    df = pd.DataFrame(data, columns=columns)

    # Hide password (security)
    if "password" in df.columns:
        df.drop(columns=["password"], inplace=True)

    st.dataframe(df, use_container_width=True)

# ---------------- UPDATE USER ----------------
st.subheader("✏ Update User")

user_id = st.number_input("Enter User ID to Update", min_value=1)
new_name = st.text_input("New Name")
new_email = st.text_input("New Email")

if st.button("Update User"):
    if not new_name.isalpha():
        st.error("⚠ Name must contain only alphabets")
    else:
        cursor.execute(
            "UPDATE users SET name=%s, email=%s WHERE user_id=%s",
            (new_name, new_email, user_id)
        )
        conn.commit()
        st.success("✅ User updated successfully!")

# ---------------- DELETE USER ----------------
st.subheader("🗑 Delete User")

delete_id = st.number_input("Enter User ID to Delete", min_value=1)

if "force_delete" not in st.session_state:
    st.session_state.force_delete = False

# First Attempt
if st.button("Delete User"):
    try:
        cursor.execute("DELETE FROM users WHERE user_id=%s", (delete_id,))
        conn.commit()
        st.success("✅ User deleted successfully!")
        st.session_state.force_delete = False

    except mysql.connector.Error:
        st.error("⚠ Cannot delete user because related payment records exist.")
        st.session_state.force_delete = True


# Show "Delete Anyway" option
if st.session_state.force_delete:
    if st.button("⚠ Delete Anyway"):
        try:
            # Delete dependent records first
            cursor.execute("DELETE FROM payment WHERE user_id=%s", (delete_id,))
            
            # Then delete user
            cursor.execute("DELETE FROM users WHERE user_id=%s", (delete_id,))
            
            conn.commit()
            st.success("🔥 User and related records deleted successfully!")
            
            st.session_state.force_delete = False

        except Exception as e:
            st.error(f"Error: {e}")