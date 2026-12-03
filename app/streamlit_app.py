
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from io import BytesIO

from src.profiler import profile_dataset


st.set_page_config(
    page_title="Dataset Intelligence Toolkit",
    page_icon="📊",
    layout="wide"
)

st.title("Dataset Intelligence Toolkit")
st.caption("Automated data profiling, quality assessment and statistical analysis")

uploaded_file = st.file_uploader(
    "Upload a CSV or Excel dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        if df.empty:
            st.error("The uploaded dataset is empty.")
            st.stop()

        result = profile_dataset(df)
        overview = result["dataset_overview"]

        st.success("Dataset loaded and profiled successfully!")

        st.subheader("Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Rows", overview["rows"])
        col2.metric("Columns", overview["columns"])
        col3.metric("Duplicate Rows", overview["duplicate_rows"])
        col4.metric("Quality Score", f'{overview["quality_score"]}%')

        st.caption(
            f'Missing cells: {overview["missing_cells"]} | '
            f'Memory usage: {overview["memory_usage_kb"]} KB'
        )

        st.divider()

        st.subheader("Data Preview")
        st.dataframe(df.head(20), width="stretch")
        
        st.subheader("Column-Level Analysis")
        profile_df = pd.DataFrame(result["column_profiles"]).T
        
        # Convert nested dictionaries and lists into display-safe strings
        for column in profile_df.columns:
             profile_df[column] = profile_df[column].apply(
                  lambda value: str(value)
                  if isinstance(value, (dict, list))
                  else value
            )
             
        st.dataframe(profile_df, width="stretch")
        st.divider()


        st.subheader("Missing Value Analysis")

        missing = df.isnull().sum()
        missing = missing[missing > 0]

        if not missing.empty:
            st.bar_chart(missing)
        else:
            st.success("No missing values found.")

        st.subheader("Correlation Analysis")

        if result["correlation_matrix"]:
            corr_df = pd.DataFrame(result["correlation_matrix"])

            fig, ax = plt.subplots(figsize=(9, 5))
            sns.heatmap(
                corr_df,
                annot=True,
                cmap="coolwarm",
                fmt=".2f",
                ax=ax
            )
            st.pyplot(fig)
            plt.close(fig)
        else:
            st.info("At least two numeric columns are required for correlation analysis.")

        st.subheader("Outlier Analysis")

        numeric_columns = df.select_dtypes(include="number").columns.tolist()

        if numeric_columns:
            selected_column = st.selectbox(
                "Select a numeric column",
                numeric_columns
            )

            selected_profile = result["column_profiles"][selected_column]

            col1, col2 = st.columns(2)
            col1.metric("IQR Outliers", selected_profile["iqr_outliers"])
            col2.metric("Z-Score Outliers", selected_profile["zscore_outliers"])

            fig, ax = plt.subplots()
            sns.boxplot(x=df[selected_column], ax=ax)
            ax.set_title(f"Outlier Distribution: {selected_column}")
            st.pyplot(fig)
            plt.close(fig)

        else:
            st.info("No numeric columns available for outlier analysis.")

        # Comprehensive downloadable report
        st.divider()
        st.subheader("Download Comprehensive Analysis")

        # 1. Dataset overview
        overview_df = pd.DataFrame([overview])

        # 2. Column-level profiles
        report_profile_df = pd.DataFrame(
            result["column_profiles"]
        ).T

        for column in report_profile_df.columns:
            report_profile_df[column] = report_profile_df[column].apply(
                lambda value: str(value)
                if isinstance(value, (dict, list))
                else value
            )

        # 3. Missing-value summary
        missing_df = pd.DataFrame({
            "Column": df.columns.astype(str),
            "Missing Values": df.isnull().sum().values,
            "Missing Percentage": (
                df.isnull().mean().values * 100
            ).round(2)
        })

        # 4. Duplicate summary
        duplicate_df = pd.DataFrame({
            "Metric": ["Total Rows", "Duplicate Rows", "Unique Rows"],
            "Value": [
                len(df),
                overview["duplicate_rows"],
                len(df) - overview["duplicate_rows"]
            ]
        })

        # 5. Correlation matrix
        correlation_df = pd.DataFrame(
            result["correlation_matrix"]
        )

        # 6. Outlier summary
        outlier_records = []

        for column in df.select_dtypes(include="number").columns:
            column_profile = result["column_profiles"][column]

            outlier_records.append({
                "Column": str(column),
                "IQR Outliers": column_profile["iqr_outliers"],
                "Z-Score Outliers": column_profile["zscore_outliers"]
            })

        outlier_df = pd.DataFrame(outlier_records)

        # Generate Excel workbook
        buffer = BytesIO()

        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            overview_df.to_excel(
                writer, sheet_name="Dataset Overview", index=False
            )

            report_profile_df.to_excel(
                writer, sheet_name="Column Profiles"
            )

            missing_df.to_excel(
                writer, sheet_name="Missing Values", index=False
            )

            duplicate_df.to_excel(
                writer, sheet_name="Duplicates", index=False
            )

            if not correlation_df.empty:
                correlation_df.to_excel(
                    writer, sheet_name="Correlations"
                )

            outlier_df.to_excel(
                writer, sheet_name="Outlier Analysis", index=False
            )

        buffer.seek(0)

        st.download_button(
            label="Download Comprehensive Excel Report",
            data=buffer.getvalue(),
            file_name="dataset_intelligence_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as error:
        st.error(f"Unable to process the dataset: {error}")

else:
    st.info("Upload a CSV or Excel file to begin your analysis.")
