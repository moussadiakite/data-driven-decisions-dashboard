"""Interactive data table component with CSV export."""

import pandas as pd
import streamlit as st


def render_data_table(
    df: pd.DataFrame,
    title: str = "",
    export_filename: str = "export.csv",
) -> None:
    """Display an interactive data table with search and CSV export.

    Args:
        df: DataFrame to display.
        title: Section title above the table.
        export_filename: Filename for the CSV download button.
    """
    if title:
        st.subheader(title)

    if df.empty:
        st.info("Aucune donnee a afficher.")
        return

    col1, col2 = st.columns([3, 1])
    with col2:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Exporter CSV",
            data=csv,
            file_name=export_filename,
            mime="text/csv",
        )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )
