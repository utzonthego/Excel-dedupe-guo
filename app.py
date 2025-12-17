import streamlit as st
import pandas as pd
from utils import load_data, aggregate_data, to_csv_download, to_excel_download

st.set_page_config(page_title="Excel Deduplicator", layout="wide")

APP_VERSION = "v1.2"

st.title(f"Excel Deduplication Tool ({APP_VERSION})")
st.sidebar.info(f"App Version: {APP_VERSION}")

st.markdown("""
Upload an Excel or CSV file. Choose columns to identify unique rows, and select how to handle the remaining data.
""")

uploaded_file = st.file_uploader("Choose a file", type=['xlsx', 'csv'])

if uploaded_file is not None:
    try:
        df = load_data(uploaded_file)
        
        if df is None:
            st.error("Could not read the file. Please ensure it is a valid Excel or CSV file.")
        else:
            st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns.")
            
            # 1. Select Unique Identifiers
            st.subheader("1. Identify Duplicates")
            st.info("Select the columns that, when combined, define a unique row.")
            
            all_columns = df.columns.tolist()
            unique_cols = st.multiselect("Select Unique Identifier Columns", all_columns)
            
            if unique_cols:
                # 2. Configure Aggregation Rules
                st.subheader("2. Resolve Duplicates")
                st.info("Choose how to handle data in the remaining columns.")
                
                remaining_cols = [c for c in all_columns if c not in unique_cols]
                
                if remaining_cols:
                    # Create a container for the rules to keep it tidy
                    # We can use columns or an expander
                    
                    rules = {}
                    
                    # Layout: Simple grid or list
                    # Let's use 3 cols per row for compactness
                    cols_per_row = 3
                    rule_cols_layout = st.columns(cols_per_row)
                    
                    options = ["Concatenate", "Sum", "Avg", "Min", "Max", "Earliest Date", "Latest Date", "Keep First", "Drop"]
                    
                    for i, col_name in enumerate(remaining_cols):
                        col_idx = i % cols_per_row
                        with rule_cols_layout[col_idx]:
                            # Default index 0 is Concatenate
                            rule = st.selectbox(
                                f"Rule for: **{col_name}**", 
                                options, 
                                key=f"rule_{col_name}",
                                index=0 
                            )
                            rules[col_name] = rule
                            
                    # 3. Process
                    st.divider()
                    if st.button("Deduplicate Data", type="primary"):
                        with st.spinner("Processing..."):
                            try:
                                result_df = aggregate_data(df, unique_cols, rules)
                                
                                st.subheader("Results")
                                st.info(f"DEBUG INFO: Input Rows: {len(df)} | Output Rows: {len(result_df)}")
                                st.write(f"Reduced from {len(df)} to {len(result_df)} rows.")
                                st.dataframe(result_df.head())
                                
                                # 4. Export
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    csv_data = to_csv_download(result_df)
                                    st.download_button(
                                        label="Download as CSV",
                                        data=csv_data,
                                        file_name="deduplicated_data.csv",
                                        mime="text/csv"
                                    )
                                    
                                with col2:
                                    excel_data = to_excel_download(result_df)
                                    st.download_button(
                                        label="Download as Excel",
                                        data=excel_data,
                                        file_name="deduplicated_data.xlsx",
                                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                    )
                                    
                            except Exception as e:
                                st.error(f"An error occurred during processing: {e}")
                                # st.exception(e) # For debugging
                else:
                    st.warning("All columns selected as identifiers. No duplicates to resolve other than exact matches.")
                    # Still allow processing if they just want unique rows based on ALL columns?
                    # The prompt implies resolving "each column".
                    # If all cols are unique identifiers, there's nothing to aggregate.
                    # Just unique() on the whole df.
                    if st.button("Deduplicate (Exact Match)", type="primary"):
                        result_df = df.drop_duplicates(subset=unique_cols)
                        st.dataframe(result_df.head())
                        # Add download buttons here too if needed, but the main flow assumes aggregation.
                        col1, col2 = st.columns(2)
                        with col1:
                             st.download_button("Download CSV", to_csv_download(result_df), "dedup_exact.csv", "text/csv")
                        with col2:
                             st.download_button("Download Excel", to_excel_download(result_df), "dedup_exact.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    except Exception as e:
        st.error(f"Error loading file: {e}")
