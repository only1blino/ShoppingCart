import streamlit as st
import pandas as pd

st.set_page_config(page_title="Blino Supermart", page_icon="🛒",layout="centered", initial_sidebar_state= "auto", menu_items={
    "Get Help": "https://yoursite.com/help",
        "Report a bug": "https://yoursite.com/bugs",
        "About": "# Blino Supermart\n***Built by Blino Solu***."})

# 1. Initialize session state
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'inventory' not in st.session_state:
    st.session_state.inventory = {
        'rice': 100, 'beans': 75, 'tomatoes': 89, 
        'chicken': 500, 'turkey': 1200, 'fish': 450  
    }

st.header("🛒 Blino Supermart")

# 2. Input Section
with st.form("inventory_form", clear_on_submit=True):
    col_a, col_b = st.columns([2, 1])
    food_name = col_a.selectbox('Stocks', options=['rice','beans', 'tomatoes', "chicken", "turkey", "fish"])
    quantity = col_b.number_input("Quantity", min_value=1, step=1)
    submitted = st.form_submit_button("Add to Cart")

    if submitted:
        if food_name in st.session_state.inventory:
            price = st.session_state.inventory[food_name]
            st.session_state.cart.append({
                "Item": food_name.capitalize(),
                "Qty": int(quantity),
                "Price": float(price),
                "Subtotal": float(price * quantity)
            })
            st.rerun()
        else:
            st.error("Item not found.")

# 3. Editable Cart & Logic
if st.session_state.cart:
    st.subheader("Your Cart")
    df_cart = pd.DataFrame(st.session_state.cart)
    
    # Allow editing only the Qty column
    edited_df = st.data_editor(
        df_cart, 
        num_rows="dynamic", 
        use_container_width=True,
        hide_index=True,
        disabled=["Item", "Price", "Subtotal"] 
    )

    # Recalculate Subtotal if Qty changed
    edited_df["Subtotal"] = edited_df["Qty"] * edited_df["Price"]

    # Sync back to session state if changes occurred
    if not edited_df.equals(df_cart):
        st.session_state.cart = edited_df.to_dict('records')
        st.rerun()

    # 4. Totals & Receipt
    total_sub = edited_df["Subtotal"].sum()
    total_tax = total_sub * 0.13
    grand_total = total_sub + total_tax

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Subtotal", f"${total_sub:.2f}")
    c2.metric("Tax (13%)", f"${total_tax:.2f}")
    c3.metric("Total", f"${grand_total:.2f}")

    # Export to CSV
    csv_receipt = edited_df.to_csv(index=False).encode('utf-8')
    
    col_btn1, col_btn2 = st.columns(2)
    col_btn1.download_button(
        label="Download Receipt (CSV)",
        data=csv_receipt,
        file_name="blino_receipt.csv",
        mime="text/csv",
        use_container_width=True
    )
    
    if col_btn2.button("Empty Cart", use_container_width=True):
        st.session_state.cart = []
        st.rerun()
