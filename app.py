
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import io
import hashlib


st.set_page_config(
    page_title="Smart Data Analytics Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


defaults = {
    "raw_df": None,
    "cleaned_df": None,
    "file_name": None,
    "file_hash": None,
    "cleaning_report": None,
    "data_source": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


st.markdown("""
<style>
.stApp {
    background: #0B1120;
    color: #E2E8F0;
}
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263247;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #F8FAFC !important;
}
p, label, span {
    color: #CBD5E1;
}
[data-testid="stMetric"] {
    background: #172338;
    border: 1px solid #263B59;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricValue"] {
    color: #38BDF8;
}
.stButton > button {
    background: #2563EB;
    color: white;
    border: 0;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: 600;
}
.stButton > button:hover {
    background: #1D4ED8;
    color: white;
}
[data-testid="stFileUploader"] {
    background: #172338;
    border: 1px dashed #3B82F6;
    border-radius: 12px;
    padding: 15px;
}
hr {
    border-color: #263B59;
}
</style>
""", unsafe_allow_html=True)


def get_active_data():
    """Return cleaned data when available, otherwise raw data."""
    if st.session_state.cleaned_df is not None:
        return st.session_state.cleaned_df

    return st.session_state.raw_df


def save_new_data(data, name, source):
    """Save newly imported data and reset previous cleaning results."""
    st.session_state.raw_df = data.copy()
    st.session_state.cleaned_df = None
    st.session_state.file_name = name
    st.session_state.cleaning_report = None
    st.session_state.data_source = source


def show_kpis(df):
    """Display dynamic dataset KPIs."""

    total_rows = len(df)
    total_columns = len(df.columns)
    missing_values = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Rows", f"{total_rows:,}")
    c2.metric("Total Columns", f"{total_columns:,}")
    c3.metric("Missing Values", f"{missing_values:,}")
    c4.metric("Duplicate Rows", f"{duplicate_rows:,}")


def clean_data(df, numeric_method, categorical_method,
               custom_value, remove_duplicates, strip_text):
    """Clean a copy of the dataset and generate a cleaning report."""

    cleaned = df.copy()

    before_rows = len(cleaned)
    before_columns = len(cleaned.columns)
    before_missing = int(cleaned.isna().sum().sum())
    before_duplicates = int(cleaned.duplicated().sum())

    # Remove completely empty rows and columns
    cleaned = cleaned.dropna(how="all")
    cleaned = cleaned.dropna(axis=1, how="all")

    # Remove duplicate rows
    if remove_duplicates:
        cleaned = cleaned.drop_duplicates()

    # Remove leading and trailing spaces from text columns
    if strip_text:
        text_columns = cleaned.select_dtypes(
            include=["object", "string"]
        ).columns

        for col in text_columns:
            cleaned[col] = cleaned[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

    # Handle missing values
    for col in cleaned.columns:

        if cleaned[col].isna().sum() == 0:
            continue

        if pd.api.types.is_numeric_dtype(cleaned[col]):

            if numeric_method == "Median":
                cleaned[col] = cleaned[col].fillna(
                    cleaned[col].median()
                )

            elif numeric_method == "Mean":
                cleaned[col] = cleaned[col].fillna(
                    cleaned[col].mean()
                )

            elif numeric_method == "Zero":
                cleaned[col] = cleaned[col].fillna(0)

        else:

            if categorical_method == "Mode":
                modes = cleaned[col].mode(dropna=True)

                if not modes.empty:
                    cleaned[col] = cleaned[col].fillna(modes.iloc[0])
                else:
                    cleaned[col] = cleaned[col].fillna(custom_value)

            elif categorical_method == "Custom Value":
                cleaned[col] = cleaned[col].fillna(custom_value)

    report = {
        "rows_before": before_rows,
        "rows_after": len(cleaned),
        "columns_before": before_columns,
        "columns_after": len(cleaned.columns),
        "missing_before": before_missing,
        "missing_after": int(cleaned.isna().sum().sum()),
        "duplicates_before": before_duplicates,
        "duplicates_after": int(cleaned.duplicated().sum())
    }

    return cleaned, report


def export_excel(df):
    """Convert a DataFrame into an Excel file in memory."""

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Analytics Data")

    return output.getvalue()


with st.sidebar:

    st.markdown("# 📊 DATA STUDIO")
    st.caption("SMART DATA ANALYTICS PLATFORM")
    st.divider()

    st.markdown("### WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Data Upload",
            "Data Cleaning",
            "Data Analytics",
            "Visualizations",
            "Export Reports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### DATA STATUS")

    if st.session_state.raw_df is not None:
        st.success("Dataset Loaded")
        st.caption(f"Source: {st.session_state.data_source}")
    else:
        st.warning("No Dataset Loaded")

    st.divider()
    st.caption("Smart Data Analytics Studio | Version 3.0")


st.title("📊 Smart Data Analytics Studio")
st.caption("Transform Raw Data Into Meaningful Business Insights")
st.divider()



if page == "Data Upload":

    st.header("📂 Data Import Center")
    st.write("Upload CSV or Excel files, or connect to MySQL.")

    upload_tab, mysql_tab = st.tabs(
        ["CSV / Excel Upload", "MySQL Database"]
    )

    with upload_tab:

        uploaded_file = st.file_uploader(
            "Choose your dataset",
            type=["csv", "xlsx", "xls"],
            key="main_file_uploader"
        )

        if uploaded_file is not None:

            file_bytes = uploaded_file.getvalue()
            current_hash = hashlib.md5(file_bytes).hexdigest()

            if current_hash != st.session_state.file_hash:

                try:
                    if uploaded_file.name.lower().endswith(".csv"):
                        data = pd.read_csv(io.BytesIO(file_bytes))
                    else:
                        data = pd.read_excel(io.BytesIO(file_bytes))

                    if data.empty:
                        st.warning("The uploaded file contains no data.")
                    else:
                        save_new_data(
                            data,
                            uploaded_file.name,
                            "CSV / Excel"
                        )
                        st.session_state.file_hash = current_hash
                        st.success("Dataset uploaded successfully!")

                except Exception as e:
                    st.error(f"Unable to read file: {e}")

        if st.session_state.raw_df is not None:
            st.subheader("Current Dataset")

            st.write(f"**File:** {st.session_state.file_name}")
            st.write(f"**Rows:** {len(st.session_state.raw_df):,}")
            st.write(f"**Columns:** {len(st.session_state.raw_df.columns):,}")

            st.dataframe(
                st.session_state.raw_df.head(100),
                use_container_width=True
            )

    with mysql_tab:

        st.subheader("Connect to MySQL")

        with st.form("mysql_connection_form"):

            host = st.text_input("Host", value="localhost")
            port = st.number_input(
                "Port", min_value=1, max_value=65535, value=3306
            )
            username = st.text_input("Username", value="root")
            password = st.text_input("Password", type="password")
            database = st.text_input("Database Name")
            query = st.text_area(
                "SQL Query",
                value="SELECT * FROM your_table LIMIT 1000"
            )

            connect_button = st.form_submit_button("Connect & Load Data")

        if connect_button:

            try:
                import mysql.connector

                connection = mysql.connector.connect(
                    host=host,
                    port=int(port),
                    user=username,
                    password=password,
                    database=database
                )

                cursor = connection.cursor(dictionary=True)
                cursor.execute(query)

                if cursor.description is None:
                    st.error("Your query did not return a result set.")
                else:
                    rows = cursor.fetchall()
                    data = pd.DataFrame(rows)

                    if data.empty:
                        st.warning("The query returned no rows.")
                    else:
                        save_new_data(
                            data,
                            f"MySQL: {database}",
                            "MySQL"
                        )
                        st.success("MySQL data loaded successfully!")

                cursor.close()
                connection.close()

            except ImportError:
                st.error(
                    "MySQL connector is missing. Install "
                    "mysql-connector-python."
                )

            except Exception as e:
                st.error(f"MySQL connection failed: {e}")

        if (
            st.session_state.raw_df is not None
            and st.session_state.data_source == "MySQL"
        ):
            st.dataframe(
                st.session_state.raw_df.head(100),
                use_container_width=True
            )

df = get_active_data()



if page == "Overview":

    st.header("🏠 Dashboard Overview")

    if df is not None:

        st.success(
            f"Active Dataset: {st.session_state.file_name}"
        )

        show_kpis(df)

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Dataset Information")

            info = pd.DataFrame({
                "Column": df.columns,
                "Data Type": df.dtypes.astype(str).values,
                "Missing Values": df.isna().sum().values,
                "Unique Values": df.nunique().values
            })

            st.dataframe(info, use_container_width=True)

        with right:
            st.subheader("Data Type Distribution")

            dtype_counts = (
                df.dtypes.astype(str)
                .value_counts()
                .reset_index()
            )

            dtype_counts.columns = ["Data Type", "Count"]

            fig = px.pie(
                dtype_counts,
                names="Data Type",
                values="Count",
                hole=0.45,
                title="Column Data Types"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Dataset Preview")
        st.dataframe(df.head(100), use_container_width=True)

        if st.session_state.cleaned_df is not None:
            st.info("Showing cleaned dataset.")
        else:
            st.caption("Showing original uploaded dataset.")

    else:
        st.info("Go to Data Upload and upload a dataset to begin.")


elif page == "Data Cleaning":

    st.header("🧹 Data Cleaning Studio")

    if df is not None:

        st.subheader("Cleaning Configuration")

        col1, col2 = st.columns(2)

        with col1:
            numeric_method = st.selectbox(
                "Numeric Missing Values",
                ["Median", "Mean", "Zero", "Leave As Is"]
            )

            categorical_method = st.selectbox(
                "Categorical Missing Values",
                ["Mode", "Custom Value", "Leave As Is"]
            )

        with col2:
            custom_value = st.text_input(
                "Custom Missing Value",
                value="Unknown"
            )

            remove_duplicates = st.checkbox(
                "Remove Duplicate Rows",
                value=True
            )

            strip_text = st.checkbox(
                "Remove Extra Spaces From Text",
                value=True
            )

        st.divider()

        if st.button("🚀 Clean Dataset", use_container_width=True):

            try:
                cleaned, report = clean_data(
                    st.session_state.raw_df,
                    numeric_method,
                    categorical_method,
                    custom_value,
                    remove_duplicates,
                    strip_text
                )

                if numeric_method == "Leave As Is":
                    # Numeric columns remain unchanged.
                    pass

                if categorical_method == "Leave As Is":
                    # Categorical columns remain unchanged.
                    pass

                st.session_state.cleaned_df = cleaned
                st.session_state.cleaning_report = report

                st.success("Dataset cleaning completed!")

            except Exception as e:
                st.error(f"Cleaning failed: {e}")

        report = st.session_state.cleaning_report

        if report is not None:

            st.subheader("Cleaning Report")

            r1, r2, r3, r4 = st.columns(4)

            r1.metric(
                "Rows Removed",
                report["rows_before"] - report["rows_after"]
            )

            r2.metric(
                "Columns Removed",
                report["columns_before"] - report["columns_after"]
            )

            r3.metric(
                "Missing Values Removed",
                report["missing_before"] - report["missing_after"]
            )

            r4.metric(
                "Duplicates Removed",
                report["duplicates_before"] - report["duplicates_after"]
            )

            comparison = pd.DataFrame({
                "Metric": [
                    "Rows",
                    "Columns",
                    "Missing Values",
                    "Duplicate Rows"
                ],
                "Before Cleaning": [
                    report["rows_before"],
                    report["columns_before"],
                    report["missing_before"],
                    report["duplicates_before"]
                ],
                "After Cleaning": [
                    report["rows_after"],
                    report["columns_after"],
                    report["missing_after"],
                    report["duplicates_after"]
                ]
            })

            st.subheader("Before vs After")
            st.dataframe(comparison, use_container_width=True)

            st.subheader("Cleaned Dataset Preview")
            st.dataframe(
                st.session_state.cleaned_df.head(100),
                use_container_width=True
            )

        else:
            st.info("Choose your cleaning options and click Clean Dataset.")

    else:
        st.warning("Please upload a dataset first.")

elif page == "Data Analytics":

    st.header("📊 Data Analytics & Profiling")

    if df is not None:

        show_kpis(df)

        st.divider()

        st.subheader("Statistical Summary")

        st.dataframe(
            df.describe(include="all").transpose(),
            use_container_width=True
        )

        st.divider()

        st.subheader("Missing Value Analysis")

        missing = df.isna().sum().reset_index()
        missing.columns = ["Column", "Missing Values"]

        missing = missing[missing["Missing Values"] > 0]

        if not missing.empty:

            fig = px.bar(
                missing,
                x="Column",
                y="Missing Values",
                title="Missing Values by Column",
                text="Missing Values"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.success("No missing values found.")

        st.subheader("Column-Level Analysis")

        selected_column = st.selectbox(
            "Select a column",
            df.columns.tolist()
        )

        column_data = df[selected_column]

        a, b, c = st.columns(3)

        a.metric("Unique Values", f"{column_data.nunique():,}")
        b.metric("Missing Values", f"{column_data.isna().sum():,}")
        c.metric("Data Type", str(column_data.dtype))

        if pd.api.types.is_numeric_dtype(column_data):

            st.write("Minimum:", column_data.min())
            st.write("Maximum:", column_data.max())
            st.write("Mean:", column_data.mean())
            st.write("Median:", column_data.median())
            st.write("Standard Deviation:", column_data.std())

        else:

            st.write("Most Frequent Values")

            frequency = (
                column_data.astype(str)
                .value_counts()
                .head(15)
                .reset_index()
            )

            frequency.columns = ["Value", "Count"]

            st.dataframe(frequency, use_container_width=True)

    else:
        st.warning("Please upload a dataset first.")

elif page == "Visualizations":

    st.header("📈 Interactive Visualization Studio")

    if df is not None:

        chart_type = st.selectbox(
            "Choose Visualization",
            [
                "Bar Chart",
                "Line Chart",
                "Pie Chart",
                "Histogram",
                "Scatter Plot",
                "Box Plot",
                "Area Chart",
                "Correlation Heatmap"
            ]
        )

        numeric_columns = df.select_dtypes(
            include=np.number
        ).columns.tolist()

        all_columns = df.columns.tolist()

        if chart_type == "Correlation Heatmap":

            if len(numeric_columns) >= 2:

                correlation = df[numeric_columns].corr(
                    numeric_only=True
                )

                fig = px.imshow(
                    correlation,
                    text_auto=True,
                    aspect="auto",
                    title="Correlation Heatmap",
                    color_continuous_scale="RdBu_r"
                )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.warning(
                    "At least two numeric columns are required."
                )

        elif chart_type == "Pie Chart":

            category = st.selectbox(
                "Select Category Column",
                all_columns,
                key="pie_category"
            )

            pie_data = (
                df[category]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .head(15)
                .reset_index()
            )

            pie_data.columns = ["Category", "Count"]

            fig = px.pie(
                pie_data,
                names="Category",
                values="Count",
                hole=0.35,
                title=f"Distribution of {category}"
            )

            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Histogram":

            if numeric_columns:

                x = st.selectbox(
                    "Select Numeric Column",
                    numeric_columns,
                    key="hist_x"
                )

                fig = px.histogram(
                    df,
                    x=x,
                    title=f"Distribution of {x}",
                    marginal="box"
                )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.warning("No numeric columns found.")

        elif chart_type == "Box Plot":

            if numeric_columns:

                y = st.selectbox(
                    "Select Numeric Column",
                    numeric_columns,
                    key="box_y"
                )

                category_options = ["None"] + all_columns

                category = st.selectbox(
                    "Group By (Optional)",
                    category_options,
                    key="box_category"
                )

                if category == "None":
                    fig = px.box(df, y=y, title=f"Box Plot: {y}")
                else:
                    fig = px.box(
                        df,
                        x=category,
                        y=y,
                        title=f"{y} by {category}"
                    )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.warning("No numeric columns found.")

        elif chart_type in [
            "Bar Chart",
            "Line Chart",
            "Area Chart",
            "Scatter Plot"
        ]:

            if not numeric_columns:
                st.warning("At least one numeric column is required.")

            else:

                if chart_type == "Scatter Plot" and len(numeric_columns) >= 2:

                    x = st.selectbox(
                        "X Axis",
                        numeric_columns,
                        key="scatter_x"
                    )

                    y_options = [
                        col for col in numeric_columns if col != x
                    ]

                    y = st.selectbox(
                        "Y Axis",
                        y_options,
                        key="scatter_y"
                    )

                    fig = px.scatter(
                        df,
                        x=x,
                        y=y,
                        title=f"{y} vs {x}",
                        hover_data=all_columns[:5]
                    )

                else:

                    x = st.selectbox(
                        "X Axis",
                        all_columns,
                        key=f"{chart_type}_x"
                    )

                    y = st.selectbox(
                        "Y Axis",
                        numeric_columns,
                        key=f"{chart_type}_y"
                    )

                    if chart_type == "Bar Chart":
                        fig = px.bar(
                            df,
                            x=x,
                            y=y,
                            title=f"{y} by {x}"
                        )

                    elif chart_type == "Line Chart":
                        fig = px.line(
                            df,
                            x=x,
                            y=y,
                            title=f"{y} by {x}",
                            markers=True
                        )

                    else:
                        fig = px.area(
                            df,
                            x=x,
                            y=y,
                            title=f"{y} by {x}"
                        )

                st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Please upload a dataset first.")


elif page == "Export Reports":

    st.header("📥 Export Center")

    if df is not None:

        st.success("Your dataset is ready to export.")

        st.write(f"File: {st.session_state.file_name}")
        st.write(f"Rows: {len(df):,}")
        st.write(f"Columns: {len(df.columns):,}")

        st.divider()

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name="analytics_data.csv",
            mime="text/csv",
            use_container_width=True
        )

        excel_data = export_excel(df)

        st.download_button(
            "⬇️ Download Excel",
            data=excel_data,
            file_name="analytics_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

        st.divider()

        st.subheader("Export Preview")
        st.dataframe(df.head(50), use_container_width=True)

    else:
        st.warning("Please upload a dataset first.")



st.divider()

st.caption(
    "Smart Data Analytics Studio | Built with Streamlit, "
    "Pandas, NumPy and Plotly"
)
