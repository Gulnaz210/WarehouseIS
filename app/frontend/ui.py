import os
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="WarehouseIS | Қойма басқару", page_icon="📦",
                   layout="wide", initial_sidebar_state="expanded")

BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family: 'Inter', sans-serif;}
.stApp {background: linear-gradient(135deg,#f5f7fb 0%,#eef2f8 100%);}
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1450px;}
.hero {background: linear-gradient(115deg,#111c3a 0%,#243b70 55%,#3565a8 100%);
       padding: 30px 34px; border-radius: 22px; color: white; margin-bottom: 22px;
       box-shadow: 0 14px 35px rgba(22,42,82,.16);}
.hero h1 {font-size: 2.1rem; font-weight: 800; margin: 0 0 8px 0; color: white;}
.hero p {font-size: 1rem; opacity:.84; margin:0;}
.metric-card {background:white; border:1px solid #e5eaf2; padding:18px 20px;
              border-radius:16px; box-shadow:0 5px 18px rgba(25,45,80,.05);}
.metric-label {color:#69758b; font-size:.88rem; font-weight:600;}
.metric-value {color:#172747; font-size:1.75rem; font-weight:800; margin-top:4px;}
.section-note {color:#68758b; margin-top:-8px; margin-bottom:18px;}
div[data-testid="stTabs"] button {font-weight:650;}
div.stButton > button[kind="primary"] {border-radius:10px;}
[data-testid="stDataFrame"] {border:1px solid #e3e8f0; border-radius:12px; overflow:hidden;}
</style>
""", unsafe_allow_html=True)


def api_get(path):
    try:
        r = requests.get(f"{BASE_URL}{path}", timeout=8)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        st.error(f"API байланысы жоқ: {exc}")
        return None


def api_write(method, path, **kwargs):
    try:
        r = requests.request(method, f"{BASE_URL}{path}", timeout=8, **kwargs)
        if r.ok:
            st.success("Операция сәтті орындалды.")
            st.rerun()
        else:
            try:
                detail = r.json().get("detail", r.text)
            except ValueError:
                detail = r.text
            st.error(f"Қате ({r.status_code}): {detail}")
    except requests.RequestException as exc:
        st.error(f"API қатесі: {exc}")


products = api_get("/products")
categories = api_get("/categories")
suppliers = api_get("/suppliers")
movements = api_get("/movements")

st.markdown("""
<div class="hero">
  <h1>📦 WarehouseIS</h1>
  <p>Қоймадағы тауарларды есепке алу және басқарудың ақпараттық жүйесі</p>
</div>
""", unsafe_allow_html=True)

if products is None or categories is None or suppliers is None:
    st.warning("Backend іске қосылғанын тексеріңіз. Docker арқылы docker compose up --build командасын орындаңыз.")
    st.stop()

products = products or []
categories = categories or []
suppliers = suppliers or []
movements = movements or []

total_units = sum(p["quantity"] for p in products)
stock_value = sum(p["price"] * p["quantity"] for p in products)
low_stock = sum(1 for p in products if p["quantity"] <= 5)

m1, m2, m3, m4 = st.columns(4)
metrics = [
    ("Тауар түрлері", len(products), "📦"),
    ("Қоймадағы бірлік", total_units, "🧮"),
    ("Қойма құны", f"{stock_value:,.0f} ₸", "💰"),
    ("Аз қалған тауар", low_stock, "⚠️"),
]
for col, (label, value, emoji) in zip([m1,m2,m3,m4], metrics):
    with col:
        st.markdown(f'<div class="metric-card"><div class="metric-label">{emoji} {label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

st.write("")
tab_overview, tab_add, tab_edit, tab_stock, tab_history = st.tabs([
    "📋 Тауарлар", "➕ Жаңа тауар", "✏️ Өзгерту / жою", "🔁 Қойма қозғалысы", "🕘 Тарих"
])

category_map = {c["id"]: c["name"] for c in categories}
supplier_map = {s["id"]: s["name"] for s in suppliers}
product_map = {p["id"]: p for p in products}

with tab_overview:
    st.subheader("Қоймадағы тауарлар")
    st.markdown('<p class="section-note">Тауарларды іздеңіз, санат бойынша сүзгіден өткізіңіз және қалдықтарды бақылаңыз.</p>', unsafe_allow_html=True)
    f1, f2 = st.columns([2,1])
    with f1:
        search = st.text_input("🔎 Іздеу", placeholder="Тауар атауын енгізіңіз...")
    with f2:
        cat_options = ["Барлық санаттар"] + [c["name"] for c in categories]
        selected_cat = st.selectbox("Санат", cat_options)
    filtered = [p for p in products if search.lower() in p["name"].lower()]
    if selected_cat != "Барлық санаттар":
        filtered = [p for p in filtered if category_map.get(p["category_id"]) == selected_cat]
    rows = [{
        "ID": p["id"], "Тауар атауы": p["name"], "Сипаттамасы": p.get("description") or "—",
        "Санат": category_map.get(p["category_id"], "—"),
        "Жеткізуші": supplier_map.get(p["supplier_id"], "—"),
        "Бағасы (₸)": p["price"], "Саны": p["quantity"],
        "Жалпы құны (₸)": p["price"] * p["quantity"]
    } for p in filtered]
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.caption(f"Көрсетілген жазбалар: {len(rows)} / {len(products)}")
        csv = pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ Excel/CSV үшін жүктеу", csv, "warehouse_products.csv", "text/csv")
    else:
        st.info("Іздеу шарты бойынша тауар табылмады.")
    if low_stock:
        st.warning(f"Қоймада 5 немесе одан аз қалған тауар саны: {low_stock}")

with tab_add:
    st.subheader("Жаңа тауарды тіркеу")
    if not categories or not suppliers:
        st.info("Алдымен санаттар мен жеткізушілер деректер базасында болуы керек.")
    else:
        with st.form("add_product_form", clear_on_submit=True):
            name = st.text_input("Тауар атауы *")
            description = st.text_area("Сипаттамасы")
            c1, c2 = st.columns(2)
            with c1:
                price = st.number_input("Бағасы (₸) *", min_value=1.0, value=1000.0, step=500.0)
                quantity = st.number_input("Бастапқы саны *", min_value=0, value=1, step=1)
            with c2:
                cat_id = st.selectbox("Санат *", options=[c["id"] for c in categories],
                                      format_func=lambda x: category_map[x])
                sup_id = st.selectbox("Жеткізуші *", options=[s["id"] for s in suppliers],
                                      format_func=lambda x: supplier_map[x])
            submitted = st.form_submit_button("➕ Тауарды сақтау", type="primary")
            if submitted:
                if len(name.strip()) < 2:
                    st.error("Тауар атауы кемінде 2 таңбадан тұруы керек.")
                else:
                    api_write("POST", "/products", json={"name":name.strip(),"description":description,
                              "price":price,"quantity":int(quantity),"category_id":cat_id,"supplier_id":sup_id})

with tab_edit:
    st.subheader("Тауар мәліметтерін өзгерту немесе жою")
    if products:
        selected_id = st.selectbox("Тауарды таңдаңыз", options=list(product_map),
                                   format_func=lambda x: f'#{x} — {product_map[x]["name"]}')
        p = product_map[selected_id]
        with st.form("edit_product_form"):
            new_name = st.text_input("Атауы", value=p["name"])
            new_desc = st.text_area("Сипаттамасы", value=p.get("description") or "")
            e1,e2 = st.columns(2)
            with e1:
                new_price = st.number_input("Бағасы (₸)", min_value=1.0, value=float(p["price"]))
                new_qty = st.number_input("Саны", min_value=0, value=int(p["quantity"]), step=1)
            with e2:
                new_cat = st.selectbox("Санат", options=[c["id"] for c in categories],
                                       index=[c["id"] for c in categories].index(p["category_id"]),
                                       format_func=lambda x: category_map[x])
                new_sup = st.selectbox("Жеткізуші", options=[s["id"] for s in suppliers],
                                       index=[s["id"] for s in suppliers].index(p["supplier_id"]),
                                       format_func=lambda x: supplier_map[x])
            save = st.form_submit_button("💾 Өзгерістерді сақтау", type="primary")
            if save:
                api_write("PUT", f"/products/{selected_id}", json={"name":new_name,"description":new_desc,
                          "price":new_price,"quantity":int(new_qty),"category_id":new_cat,"supplier_id":new_sup})
        st.divider()
        confirm = st.checkbox("Тауарды жоюды растаймын")
        if st.button("🗑️ Таңдалған тауарды жою", disabled=not confirm):
            api_write("DELETE", f"/products/{selected_id}")
    else:
        st.info("Өзгерту үшін тауарлар жоқ.")

with tab_stock:
    st.subheader("Тауар кірісі мен шығысы")
    if products:
        with st.form("movement_form"):
            pid = st.selectbox("Тауар", options=list(product_map),
                               format_func=lambda x: f'#{x} — {product_map[x]["name"]} (қалдық: {product_map[x]["quantity"]})')
            movement_type = st.radio("Операция түрі", ["Приход", "Расход"], horizontal=True)
            amount = st.number_input("Саны", min_value=1, value=1, step=1)
            move = st.form_submit_button("Операцияны тіркеу", type="primary")
            if move:
                api_write("POST", f"/products/{pid}/movements",
                          params={"movement_type":movement_type,"quantity":int(amount)})
    else:
        st.info("Қозғалыс тіркеу үшін алдымен тауар қосыңыз.")

with tab_history:
    st.subheader("Қойма операцияларының тарихы")
    if movements:
        history_rows = []
        for m in movements:
            prod = product_map.get(m["product_id"], {})
            history_rows.append({"Күні":m.get("movement_date","")[:19].replace("T"," "),
                                 "Тауар":prod.get("name", f'ID {m["product_id"]}'),
                                 "Операция":m["movement_type"], "Саны":m["quantity"]})
        st.dataframe(pd.DataFrame(history_rows), use_container_width=True, hide_index=True)
    else:
        st.info("Әзірге қойма операциялары тіркелмеген.")

st.markdown("---")
st.caption("WarehouseIS • Қоймадағы тауарларды есепке алу жүйесі • 2.0.0")
