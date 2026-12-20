import streamlit as st
from clean_pipeline import process_uploads

st.set_page_config(page_title="Multi-School M&E Data Bridge", layout="wide")

st.title("Multi-School M&E Data Hygiene & Consolidation")
st.caption(
    "Upload messy school Excel or CSV submissions to validate records, quarantine errors, "
    "and download donor-ready exports."
)

uploaded_files = st.file_uploader(
    "Upload school files (.xlsx, .xls, .csv)",
    type=["xlsx", "xls", "csv"],
    accept_multiple_files=True,
)

if uploaded_files:
    payload = [(f.name, f.getvalue()) for f in uploaded_files]
    result = process_uploads(payload)

    master_df = result["master_df"]
    summary_df = result["summary_df"]
    error_df = result["error_df"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows Ingested", result["total_rows"])
    col2.metric("Clean Records", len(master_df))
    col3.metric("Quarantined Rows", len(error_df))

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            label="Download master_clean_data.xlsx",
            data=result["master_xlsx"],
            file_name="master_clean_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with dl2:
        st.download_button(
            label="Download error_log.xlsx",
            data=result["error_xlsx"],
            file_name="error_log.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    tab_clean, tab_summary, tab_errors = st.tabs(
        ["Master Clean Data", "School Summary", "Error Log"]
    )
    with tab_clean:
        st.dataframe(master_df, use_container_width=True)
    with tab_summary:
        st.dataframe(summary_df, use_container_width=True)
    with tab_errors:
        st.dataframe(error_df, use_container_width=True)
else:
    st.info("Select one or more school spreadsheets to run validation.")