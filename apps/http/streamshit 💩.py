# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pandas>=2.2",
#     "streamlit>=1.41",
# ]
# ///


'''bash
uv run --with streamlit \
--with pandas \
-- streamlit run \
"/workspaces/fastapi-repo/apps/http/streamshit 💩.py"
'''

from datetime import date, timedelta
import random

import pandas as pd
import streamlit as st


REQUIRED_COLUMNS = ("date", "region", "category", "product", "units", "revenue")
PRODUCTS = {
    "Tecnologia": [("Laptop", 950), ("Tablet", 420), ("Cuffie", 85)],
    "Casa": [("Lampada", 45), ("Sedia", 180), ("Macchina del caffè", 130)],
    "Sport": [("Bicicletta", 620), ("Tappetino yoga", 35), ("Zaino", 75)],
    "Libri": [("Romanzo", 18), ("Saggio", 24), ("Manuale", 39)],
}
REGIONS = ["Nord", "Centro", "Sud", "Isole"]


@st.cache_data
def create_demo_data() -> pd.DataFrame:
    generator = random.Random(2025)
    start = date.today() - timedelta(days=364)
    rows = []

    for day_offset in range(365):
        order_date = start + timedelta(days=day_offset)
        for _ in range(3):
            category = generator.choice(list(PRODUCTS))
            product, unit_price = generator.choice(PRODUCTS[category])
            units = generator.randint(1, 5)
            rows.append(
                {
                    "date": order_date,
                    "region": generator.choice(REGIONS),
                    "category": category,
                    "product": product,
                    "units": units,
                    "revenue": round(units * unit_price * generator.uniform(0.9, 1.1), 2),
                }
            )

    data = pd.DataFrame(rows)
    data["date"] = pd.to_datetime(data["date"])
    return data


def load_uploaded_data(uploaded_file) -> pd.DataFrame | None:
    try:
        data = pd.read_csv(uploaded_file)
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        st.error(f"Non riesco a leggere il CSV: {error}")
        return None

    missing_columns = set(REQUIRED_COLUMNS) - set(data.columns)
    if missing_columns:
        st.error(f"Nel CSV mancano queste colonne: {', '.join(sorted(missing_columns))}.")
        return None

    data = data[list(REQUIRED_COLUMNS)].copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["units"] = pd.to_numeric(data["units"], errors="coerce")
    data["revenue"] = pd.to_numeric(data["revenue"], errors="coerce")
    for column in ("region", "category", "product"):
        data[column] = data[column].astype("string").str.strip()

    invalid_rows = (
        data[list(REQUIRED_COLUMNS)].isna().any(axis=1)
        | data[["region", "category", "product"]].eq("").any(axis=1)
        | data["units"].lt(0)
        | data["revenue"].lt(0)
    )
    if invalid_rows.any():
        st.error(
            f"Il CSV contiene {int(invalid_rows.sum())} righe non valide. "
            "Controlla date, testo, unità e ricavi."
        )
        return None

    if data.empty:
        st.error("Il CSV non contiene righe.")
        return None

    data["date"] = data["date"].dt.normalize()
    return data


def main() -> None:
    st.set_page_config(
        page_title="Streamshit 💩",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.title("Streamshit 💩")
    st.caption("Una dashboard interattiva per esplorare vendite e ordini.")

    with st.sidebar:
        st.header("Dati")
        uploaded_file = st.file_uploader("Carica un CSV", type=["csv"])

    if uploaded_file is None:
        data = create_demo_data()
        st.sidebar.info(
            "Stai visualizzando dati dimostrativi. Puoi caricare un CSV per sostituirli."
        )
    else:
        data = load_uploaded_data(uploaded_file)
        if data is None:
            st.stop()

    min_date = data["date"].min().date()
    max_date = data["date"].max().date()

    with st.sidebar:
        st.header("Filtri")
        selected_dates = st.date_input(
            "Intervallo",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
            start_date, end_date = selected_dates
        else:
            start_date = end_date = selected_dates

        available_regions = sorted(data["region"].unique())
        regions = st.multiselect(
            "Regioni",
            options=available_regions,
            default=available_regions,
        )
        available_categories = sorted(data["category"].unique())
        categories = st.multiselect(
            "Categorie",
            options=available_categories,
            default=available_categories,
        )

    filtered = data[
        data["date"].dt.date.between(start_date, end_date)
        & data["region"].isin(regions)
        & data["category"].isin(categories)
    ]

    if filtered.empty:
        st.info("Nessun risultato: prova a modificare i filtri.")
        st.stop()

    revenue = filtered["revenue"].sum()
    order_count = len(filtered)
    units_sold = filtered["units"].sum()
    metric_columns = st.columns(4)
    metric_columns[0].metric("Ricavi", f"€{revenue:,.2f}")
    metric_columns[1].metric("Ordini", f"{order_count:,}")
    metric_columns[2].metric("Unità vendute", f"{units_sold:,.0f}")
    metric_columns[3].metric("Ricavo medio per ordine", f"€{revenue / order_count:,.2f}")

    overview_tab, records_tab = st.tabs(["Panoramica", "Dati e download"])
    with overview_tab:
        chart_columns = st.columns(2)
        monthly_revenue = (
            filtered.assign(mese=filtered["date"].dt.to_period("M").astype(str))
            .groupby("mese")["revenue"]
            .sum()
            .to_frame("Ricavi (€)")
        )
        category_revenue = (
            filtered.groupby("category")["revenue"]
            .sum()
            .sort_values(ascending=True)
            .to_frame("Ricavi (€)")
        )

        with chart_columns[0]:
            st.subheader("Ricavi nel tempo")
            st.line_chart(monthly_revenue, y="Ricavi (€)")
        with chart_columns[1]:
            st.subheader("Ricavi per categoria")
            st.bar_chart(category_revenue, y="Ricavi (€)")

        st.subheader("Prodotti più venduti")
        top_products = (
            filtered.groupby("product")
            .agg(units=("units", "sum"), revenue=("revenue", "sum"))
            .sort_values("units", ascending=False)
            .head(10)
            .rename(columns={"units": "Unità", "revenue": "Ricavi (€)"})
        )
        st.dataframe(top_products)

    with records_tab:
        st.subheader("Ordini filtrati")
        st.dataframe(
            filtered.sort_values("date", ascending=False),
            hide_index=True,
        )
        st.download_button(
            "Scarica i dati filtrati (CSV)",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="vendite_filtrate.csv",
            mime="text/csv",
        )
        st.caption("Il CSV deve contenere: date, region, category, product, units e revenue.")


if __name__ == "__main__":
    main()
