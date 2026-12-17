import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Data Analytics Dashboard",
    layout="wide"
)

col1,col2=st.columns(2)

with col1:
    st.image("logo.jpg",width=200)

with col2:
    st.title("Data Clean And Analysis App")

    def load_data():
    
        file = st.file_uploader(
            "Select CSV File",
            type=["csv"]
        )
    
        if file is not None:
        
            data = pd.read_csv(file)
    
            return data
    
        return None
    
    def clean_data(df):
    
        st.subheader("Data Cleaning")
    
        if st.button("Clean Data", type="primary"):
        
            df = df.copy()
    
            # Remove empty rows
            df.dropna(how="all", inplace=True)
    
            # Remove duplicate rows
            df.drop_duplicates(inplace=True)
    
            # Missing value handling
            for col in df.columns:
            
                if df[col].isnull().any():
                
                    if pd.api.types.is_numeric_dtype(df[col]):
                    
                        df[col] = df[col].fillna(
                            df[col].median()
                        )
    
                    else:
                    
                        mode = df[col].mode()
    
                        if not mode.empty:
                            df[col] = df[col].fillna(
                                mode[0]
                            )
    
            # Text cleaning
            text_columns = df.select_dtypes(
                include="object"
            ).columns
    
            for col in text_columns:
            
                df[col] = df[col].str.strip()
    
            st.session_state.cleaned_df = df
    
            st.success("Data Cleaned Successfully!")
    
        return st.session_state.get("cleaned_df", df)
    
    
    
    def kpis(df):
    
        st.subheader("Data Analytics KPIs")
    
        col1, col2, col3, col4 = st.columns(4)
    
        col1.metric(
            "Total Rows",
            len(df)
        )
    
        col2.metric(
            "Total Columns",
            len(df.columns)
        )
    
        col3.metric(
            "Missing Values",
            df.isnull().sum().sum()
        )
    
        col4.metric(
            "Duplicates",
            df.duplicated().sum()
        )
    
    
    
    def visualizations(df):
    
        st.subheader("Data Visualization")
    
        charts = [
            "Bar Chart",
            "Line Chart",
            "Pie Chart",
            "Histogram",
            "Scatter Plot",
            "Box Plot",
            "Area Chart"
        ]
    
        chart = st.selectbox(
            "Select Chart",
            charts
        )
    
        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()
    
        if chart in ["Histogram", "Box Plot"]:
        
            if not numeric_columns:
                st.warning("No numeric columns available.")
                return
    
            y_axis = st.selectbox(
                "Select Numeric Column",
                numeric_columns
            )
    
        elif chart == "Scatter Plot":
        
            if len(numeric_columns) < 2:
                st.warning("Scatter plot requires two numeric   columns.")
                return
    
            x_axis = st.selectbox(
                "Select X Axis",
                numeric_columns
            )
    
            y_options = [
                col for col in numeric_columns
                if col != x_axis
            ]
    
            y_axis = st.selectbox(
                "Select Y Axis",
                y_options
            )
    
        else:
        
            x_axis = st.selectbox(
                "Select X Axis",
                df.columns
            )
    
            if not numeric_columns:
                st.warning("No numeric Y-axis columns   available.")
                return
    
            y_axis = st.selectbox(
                "Select Y Axis",
                numeric_columns
            )
    
        if chart not in ["Histogram", "Box Plot"]:
        
            aggregation = st.selectbox(
                "Select Aggregation",
                ["Sum", "Mean", "Count"]
            )
    
        if st.button("Generate Chart"):
        
            fig, ax = plt.subplots(figsize=(10, 5))
    
            if chart == "Histogram":
            
                values = pd.to_numeric(
                    df[y_axis],
                    errors="coerce"
                ).dropna()
    
                ax.hist(values, bins=20)
                ax.set_xlabel(y_axis)
                ax.set_ylabel("Frequency")
    
            elif chart == "Box Plot":
            
                values = pd.to_numeric(
                    df[y_axis],
                    errors="coerce"
                ).dropna()
    
                ax.boxplot(values)
                ax.set_ylabel(y_axis)
    
            elif chart == "Scatter Plot":
            
                plot_data = df[[x_axis, y_axis]].apply(
                    pd.to_numeric, errors="coerce"
                ).dropna()
    
                ax.scatter(
                    plot_data[x_axis],
                    plot_data[y_axis]
                )
    
                ax.set_xlabel(x_axis)
                ax.set_ylabel(y_axis)
    
            else:
            
                grouped = df.groupby(
                    x_axis,
                    dropna=False
                )[y_axis]
    
                if aggregation == "Sum":
                    data = grouped.sum()
    
                elif aggregation == "Mean":
                    data = grouped.mean()
    
                else:
                    data = grouped.count()
    
                if chart == "Pie Chart":
                
                    data = data.nlargest(10)
                    data = data[data > 0]
    
                    if data.empty:
                        plt.close(fig)
                        st.error("Pie chart needs positive  values.")
                        return
    
                    ax.pie(
                        data.values,
                        labels=data.index.astype(str),
                        autopct="%1.1f%%"
                    )
    
                elif chart == "Bar Chart":
                
                    ax.bar(
                        data.index.astype(str),
                        data.values
                    )
    
                    ax.set_xlabel(x_axis)
                    ax.set_ylabel(y_axis)
    
                elif chart == "Line Chart":
                
                    ax.plot(
                        data.index.astype(str),
                        data.values,
                        marker="o"
                    )
    
                    ax.set_xlabel(x_axis)
                    ax.set_ylabel(y_axis)
    
                elif chart == "Area Chart":
                
                    ax.fill_between(
                        range(len(data)),
                        data.values,
                        alpha=0.4
                    )
    
                    ax.set_xticks(range(len(data)))
                    ax.set_xticklabels(
                        data.index.astype(str),
                        rotation=45
                    )
    
                    ax.set_ylabel(y_axis)
    
            ax.set_title(chart)
            plt.tight_layout()
    
            st.pyplot(fig)
    
            plt.close(fig)
    
    def export_data(df):
        st.subheader("Download Report")
        csv=df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download Csv File",data=csv,    mime="text/csv")
    
    if "cleaned_df" not in st.session_state:
        st.session_state.cleaned_df=None
    
    df=load_data()
    
    if df is not None:  #reset cleaning state for a new file
        if "source_name" not in st.session_state:
            st.session_state.source_name=None
        if st.session_state.source_name!=(
            upload_name := st.session_state.get ("current_upload_name",None)
        ):
            pass
        if st.session_state.get("upload_file_name")!=st.    session_state.get("last_file"):
            pass
        #keep upload dataset in session
        if "original_df" not in st.session_state:
            st.session_state.original_df=df.copy()
            st.session_state.cleaned_df=None
    
        st.subheader("Dataset preview")
    
        st.dataframe(
            st.session_state.cleaned_df
            if st.session_state.cleaned_df is not None else     df,
            use_container_width=True
        )
        active_df=clean_data(
            st.session_state.   cleaned_df                        
            if st.session_state.cleaned_df is not None else     df  )   
    
        st.divider()
    
        kpis(active_df)
        st.divider()
    
        visualizations(active_df)
    
        st.divider()
    
        export_data(active_df)                     
    