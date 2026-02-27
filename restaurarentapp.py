
import streamlit as st
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(page_title="Restaurant Billing System", layout="wide")

# ---------------- MENU DATA ---------------- #
menu = {

    "Starters (Veg)": {
        "Veg Manchurian": 120,
        "Gobi 65": 110,
        "Paneer 65": 150,
    },

    "Main Course (Veg)": {
        "Veg Fried Rice": 140,
        "Veg Biryani": 190,
        "Paneer Butter Masala": 200,
    },

    "Main Course (Non-Veg)": {
        "Chicken Biryani": 250,
        "Mutton Biryani": 280,
    },

    # ✅ BEVERAGES SECTION ADDED
    "Beverages": {
        "Coke (250ml)": 30,
        "Coke (500ml)": 50,
        "Sprite (250ml)": 30,
        "Sprite (500ml)": 50,
        "Thums Up (250ml)": 30,
        "Thums Up (500ml)": 50,
        "Fanta (250ml)": 30,
        "Fanta (500ml)": 50,
        "Maaza (250ml)": 35,
        "Maaza (500ml)": 55,
        "Fresh Lime Soda": 50,
        "Water Bottle": 20
    },

    "Desserts": {
        "Gulab Jamun": 50,
        "Ice Cream": 60,
        "Brownie": 90,
        "Fruit Salad": 70,
    }
}

# ---------------- CART ---------------- #
if "cart" not in st.session_state:
    st.session_state.cart = {}

# ---------------- HEADER ---------------- #
st.title("🍽️ Lakshmi's Restaurant – Ordering & Billing System")
st.divider()

# ---------------- CUSTOMER DETAILS ---------------- #
customer_name = st.text_input("👤 Customer Name")

# ---------------- SEARCH ---------------- #
st.subheader("🔍 Search Menu")
search_query = st.text_input(
    "Type item name (e.g., biryani, coke, water)"
).lower()

# ---------------- MENU DISPLAY ---------------- #
st.subheader("📋 Menu")

for category, items in menu.items():
    st.markdown(f"### {category}")

    for item, price in items.items():

        if search_query and search_query not in item.lower():
            continue

        col1, col2, col3, col4 = st.columns([4, 2, 2, 2])

        with col1:
            st.write(item)

        with col2:
            st.write(f"₹ {price}")

        with col3:
            qty = st.number_input(
                "Qty",
                min_value=1,
                value=1,
                key=f"{category}_{item}"
            )

        with col4:
            if st.button("Add", key=f"add_{category}_{item}"):

                if item in st.session_state.cart:
                    st.session_state.cart[item]["qty"] += qty
                else:
                    st.session_state.cart[item] = {
                        "price": price,
                        "qty": qty
                    }

                st.success(f"{qty} x {item} added to cart")

# ---------------- CART DISPLAY ---------------- #
st.divider()
st.subheader("🛒 Order Cart")

subtotal = 0

if not st.session_state.cart:
    st.info("Cart is empty")
else:
    for item, details in list(st.session_state.cart.items()):

        col1, col2, col3, col4 = st.columns([4, 2, 2, 2])

        with col1:
            st.write(item)

        with col2:
            st.write(f"Qty: {details['qty']}")

        with col3:
            item_total = details["price"] * details["qty"]
            st.write(f"₹ {item_total}")
            subtotal += item_total

        with col4:
            if st.button("Remove", key=f"remove_{item}"):
                del st.session_state.cart[item]
                st.rerun()

# ---------------- GST ---------------- #
gst_rate = st.selectbox("Select GST (%)", [5, 18])

# ---------------- PDF FUNCTION ---------------- #
def generate_pdf_bill(customer_name, cart, gst_rate):

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, y, "Lakshmi's Restaurant")

    y -= 30
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Customer Name: {customer_name}")

    y -= 20
    c.drawString(
        50, y,
        f"Date & Time: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )

    y -= 30
    subtotal = 0

    for item, details in cart.items():
        total = details["price"] * details["qty"]
        subtotal += total

        c.drawString(50, y, f"{item} (x{details['qty']})")
        c.drawString(400, y, f"{total}")
        y -= 20

    gst_amount = subtotal * gst_rate / 100
    final_amount = subtotal + gst_amount

    y -= 20
    c.line(50, y, 500, y)
    y -= 20

    c.drawString(300, y, f"Subtotal: {subtotal}")
    y -= 20
    c.drawString(300, y, f"GST ({gst_rate}%): {gst_amount:.2f}")
    y -= 20

    c.setFont("Helvetica-Bold", 11)
    c.drawString(300, y, f"Final Amount: {final_amount:.2f}")

    y -= 40
    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, y, "🙏 Thank You! Visit Again")

    c.save()
    buffer.seek(0)

    return buffer

# ---------------- GENERATE BILL ---------------- #
if st.button("🧾 Generate Bill & Download PDF"):

    if not customer_name:
        st.warning("Please enter customer name")

    elif not st.session_state.cart:
        st.warning("Cart is empty")

    else:
        pdf = generate_pdf_bill(
            customer_name,
            st.session_state.cart,
            gst_rate
        )

        st.download_button(
            label="📥 Download PDF Bill",
            data=pdf,
            file_name="restaurant_bill.pdf",
            mime="application/pdf"
        )
        