import os
import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Склад — учёт товаров",
    page_icon="📦",
    layout="wide"
)

BASE_URL = "http://backend:8000"
st.title("📦 Информационная система учёта товаров на складе")
st.write("Просмотр и управление товарами на складе.")

st.sidebar.title("Меню")
st.sidebar.info(
    "Система предназначена для учёта товаров, "
    "категорий и поставщиков."
)

st.sidebar.markdown("---")
st.sidebar.write("Версия системы: 1.0")
st.sidebar.write("Проект: WarehouseIS")


# Получение товаров из FastAPI
def get_products():
    try:
        response = requests.get(
            f"{BASE_URL}/products",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Ошибка подключения к API: {error}")
        return []


st.header("📋 Список товаров")

if st.button("🔄 Обновить список"):
    st.rerun()

products = get_products()

if products:
    df = pd.DataFrame(products)
    st.dataframe(df, use_container_width=True)

    st.success(f"Загружено товаров: {len(products)}")
else:
    st.info("Товары пока отсутствуют.")
