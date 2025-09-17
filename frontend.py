import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# URL de tu API (ajusta si está en EC2 con dominio)
API_URL = "http://ec2-3-83-212-50.compute-1.amazonaws.com:8000/trx/get_trx_clientes"
# API_URL = "https://api.midominio.com/trx/get_trx_clientes"

st.set_page_config(page_title="Consulta Cliente", page_icon="🧑‍💼", layout="centered")

st.title("🔎 Consulta de Cliente")

# Entrada
documento = st.text_input("Ingrese documento:")

if st.button("Buscar"):
    if documento.strip() == "":
        st.warning("⚠️ Debe ingresar un documento.")
    else:
        with st.spinner("Consultando cliente..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"data": [{"clave": str(documento)}]},
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )

                if response.status_code != 200:
                    st.error(f"❌ Error {response.status_code}: {response.text}")
                else:
                    data = response.json()

                    if "data" in data and len(data["data"]) > 0:
                        clientes = data["data"]

                        st.success(f"✅ {len(clientes)} registro(s) encontrado(s)")

                        # Mostrar tabla con todos los registros
                        df = pd.DataFrame(clientes)
                        st.dataframe(
                            df[
                                [
                                    "documento",
                                    "tipo_doc",
                                    "categoria",
                                    "mnt_trx_mm",
                                    "num_trx",
                                    "pct_mnt_tot",
                                    "pct_num_trx_tot",
                                ]
                            ]
                        )

                        # Gráfico de barras: número de transacciones por categoría
                        fig1 = px.bar(
                            df,
                            x="categoria",
                            y="num_trx",
                            color="categoria",
                            title="📊 Número de transacciones por categoría",
                        )
                        st.plotly_chart(fig1, use_container_width=True)

                        # Gráfico de barras: monto transacciones por categoría
                        fig2 = px.bar(
                            df,
                            x="categoria",
                            y="mnt_trx_mm",
                            color="categoria",
                            title="💰 Monto de transacciones por categoría",
                        )
                        st.plotly_chart(fig2, use_container_width=True)

                        # Gráfico circular: proporción de monto vs número de transacciones (totales)
                        fig3 = px.pie(
                            names=["Monto total", "Número de transacciones"],
                            values=[df["pct_mnt_tot"].sum(), df["pct_num_trx_tot"].sum()],
                            title="📊 Distribución porcentual global",
                        )
                        st.plotly_chart(fig3, use_container_width=True)

                    else:
                        st.warning("⚠️ No se encontró información para este cliente.")
            except Exception as e:
                st.error(f"❌ Error en la consulta: {e}")
