import pandas as pd
import numpy as np

import io

def load_data(file):
    """
    Reads an uploaded Excel file into a pandas DataFrame.
    """
    try:
        # Check file extension to determine engine/method if needed
        # Streamlit UpLoadedFile has .name attribute
        if file.name.endswith('.xlsx'):
            df = pd.read_excel(file, engine='openpyxl')
        elif file.name.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            return None
        
        print(f"DEBUG: Loaded file {file.name}. Shape: {df.shape}")
        return df
    except Exception as e:
        return None

def clean_numeric(series):
    """
    Coerces a series to numeric, setting errors='coerce' to turn text into NaN.
    """
    return pd.to_numeric(series, errors='coerce')

def safe_sum(series):
    """
    Sum that ignores non-numeric values.
    """
    return clean_numeric(series).sum(min_count=0) # min_count=0 key for defaulting to 0 or NaN appropriately

def safe_avg(series):
    """
    Average that ignores non-numeric values.
    """
    return clean_numeric(series).mean()

def safe_min(series):
    """
    Min that ignores non-numeric values.
    """
    return clean_numeric(series).min()

def safe_max(series):
    """
    Max that ignores non-numeric values.
    """
    return clean_numeric(series).max()

def unique_concat(series, separator="; "):
    """
    Concatenates unique values in a series, separated by 'separator'.
    Drops NaN/None before concatenating.
    """
    # Drop NAs, convert to string, get unique values, sort them (optional but nice)
    items = series.dropna().astype(str).unique()
    # Basic sorting for consistency
    items = sorted(items)
    return separator.join(items)

def earliest_date(series):
    """
    Parses dates and returns the earliest one.
    """
    try:
        return pd.to_datetime(series, errors='coerce').min()
    except:
        return np.nan

def latest_date(series):
    """
    Parses dates and returns the latest one.
    """
    try:
        return pd.to_datetime(series, errors='coerce').max()
    except:
        return np.nan

def first_value(series):
    """
    Returns the first value encountered.
    """
    return series.iloc[0] if not series.empty else None

def aggregate_data(df, group_cols, rules):

    """
    Aggregates the DataFrame based on group_cols and a dictionary of rules.
    rules: { 'col_name': 'MethodName', ... }
    """
    if not group_cols:
        return df # Or raise error
    
    # Define mapping from string rule to actual function
    # We need to use partials or lambdas for separators if we want to differentiate
    # But for unique_concat, we'll assume a default or pass it in.
    # The requirement says:
    # "If exporting to .xslx, ... concatenated values separated by line breaks."
    # "If exporting to CSV, the concatenated values should be separated by semi-colons."
    # Ideally, we allow the aggregator to return a standard separator (like newline or semicolon)
    # AND handle the "CSV vs XLSX" formatting difference at the *Export* stage or 
    # we pre-calculate with a specific separator here.
    # 
    # Let's use a standard separator here, like a newline `\n` or semicolon `;`.
    # The prompt says: "Concatenate" is an aggregation choice.
    # The OUTPUT format dictates the separator.
    # Strategy: Use a default separator (e.g., "; ") for the in-memory dataframe.
    # When writing to Excel, replace "; " with "\n" and set wrap_text=True.
    # When writing to CSV, keep "; ".
    # Wait, the prompt literally says:
    # "If exporting to .xslx ... concatenated values separated by line breaks."
    # "If exporting to CSV ... concatenated values should be separated by semi-colons."
    # 
    # Let's standardize on a placeholder or use one and swap at export.
    # Let's use "; " as the separator in the dataframe.
    
    agg_funcs = {}
    
    for col, rule in rules.items():
        if rule == "Drop":
            continue
            
        if rule == "Concatenate":
            agg_funcs[col] = lambda x: unique_concat(x, separator="; ")
        elif rule == "Sum":
            agg_funcs[col] = safe_sum
        elif rule == "Avg":
            agg_funcs[col] = safe_avg
        elif rule == "Min":
            agg_funcs[col] = safe_min
        elif rule == "Max":
            agg_funcs[col] = safe_max
        elif rule == "Earliest Date":
            agg_funcs[col] = earliest_date
        elif rule == "Latest Date":
            agg_funcs[col] = latest_date
        elif rule == "Keep First":
            agg_funcs[col] = first_value
        else:
            # Default or fallback
            agg_funcs[col] = lambda x: unique_concat(x, separator="; ")

    # Perform aggregation
    # We only include cols present in group_cols OR in agg_funcs
    # Actually groupby automatically handles the group_cols.
    # We just need to maximize the agg_funcs to cover the non-group columns.
    
    # Handle columns that might not be in rules (though UI should force it).
    # If a column is in group_cols, it's the key.
    # If a column is NOT in group_cols and NOT in rules, it will be dropped by default aggregation logic
    # unless we explicitly include it. The requirement says "option to drop", implying defaults might exist.
    # But the Prompt says: "Please make concat the default options, and all columns must have a value chosen."
    # So we can trust `rules` covers everything non-dropped.

    print(f"DEBUG: Starting aggregation. Input shape: {df.shape}")
    print(f"DEBUG: Group columns: {group_cols}")
    
    # dropna=False ensures that rows with NaN in group_cols are NOT dropped.
    # They form their own group(s).
    aggregated_df = df.groupby(group_cols, as_index=False, dropna=False).agg(agg_funcs)
    
    print(f"DEBUG: Aggregation complete. Output shape: {aggregated_df.shape}")
    return aggregated_df

def to_csv_download(df):
    """
    Converts DataFrame to CSV bytes.
    Concatenated values are already separated by '; ' from aggregation.
    """
    return df.to_csv(index=False).encode('utf-8')

def to_excel_download(df):
    """
    Converts DataFrame to Excel bytes with formatting.
    Replaces '; ' with line breaks for specific columns or just generally if they look like concatenated strings.
    actually, since we don't track which cols were concatenated easily here without passing 'rules' again,
    we can just apply the replacement to all string columns or just trust the content.
    However, the prompt says "If exporting to .xslx ... concatenated values separated by line breaks."
    Our `unique_concat` uses `; `.
    So we will replace `; ` with `\n` for the Excel export.
    """
    output = io.BytesIO()
    
    # Create a copy to not mutate the original dataframe that might be used for CSV
    export_df = df.copy()
    
    # Replace '; ' with '\n' in all string columns
    # We can assume any object column might contain our concatenated strings
    for col in export_df.select_dtypes(include=['object']):
        try:
             export_df[col] = export_df[col].astype(str).str.replace('; ', '\n')
        except:
            pass

    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        export_df.to_excel(writer, index=False, sheet_name='Deduplicated Data')
        workbook = writer.book
        worksheet = writer.sheets['Deduplicated Data']
        
        # Define formats
        wrap_format = workbook.add_format({'text_wrap': True, 'valign': 'top'})
        header_format = workbook.add_format({'bold': True, 'bottom': 1, 'bg_color': '#f0f0f0'})
        
        # Apply header format
        for col_num, value in enumerate(export_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            
            # Estimate column width (optional, but nice)
            # max_len = max(export_df[value].astype(str).map(len).max(), len(value)) + 2
            # worksheet.set_column(col_num, col_num, min(max_len, 50)) # Cap width
            
        # Apply text wrap to all data cells? Or just string columns?
        # Easiest is to apply to columns that had the replacement.
        # But for "table format" generally, wrapping is good.
        # Let's apply standard width and wrap to everything or specific logic.
        # Simpler: Set a default column width and apply wrap format to full range?
        # xlsxwriter allows set_column on range.
        
        worksheet.set_column(0, len(export_df.columns) - 1, 25, wrap_format)
            
    return output.getvalue()

