import streamlit as st
from auth import authenticate_user

st.set_page_config(
    page_title="Water Can Management - Login",
    page_icon="💧",
    layout="centered"
)

if "user" not in st.session_state:
    st.session_state.user = None

st.title("💧 Water Can Management System")

if st.session_state.user is None:

    st.subheader("Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_button:
        user = authenticate_user(username, password)

        if user:
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Invalid username or password.")

else:
    user = st.session_state.user

    st.success(f"Welcome, {user['username']}!")

    st.write(f"Role: {user['role']}")

    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()