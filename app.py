import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(
    page_title="International Debt Analysis",
    layout="wide"
)


# initializing the database
def get_connection():
    return mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "root",
        database = "international_debt_analysis"
    )

# Execute table
@st.cache_data
def run_query(query: str) -> pd.DataFrame:
    conn = get_connection()
    try:
        return pd.read_sql(query, conn)
    finally:
        conn.close()


if "db_connected" not in st.session_state:
    try:
        connection = get_connection()
        
        if connection.is_connected():
            st.toast("Connected to MySQL Database")        
            st.session_state.db_connected = True
        connection.close()

    except mysql.connector.Error as err:
        st.error("Failed to connect")


def dashboard():
    st.sidebar.header("Navigation")

    options = st.sidebar.radio("Go To",["Dashboard & Overiview","Advanced SQL Engine","Power BI Dashboard"])

    if options == "Dashboard & Overiview":
        st.header("International Debt Analysis")

        df_countries = pd.read_csv("countries.csv")
        
        df_indicators = pd.read_csv("indicators.csv")
        debt_indicators = df_indicators[df_indicators["Series_Code"].str.startswith("DT.", na=False)
                           |(df_indicators["Series_Code"] == "FI.RES.TOTL.DT.ZS")]
        
        df_debt = pd.read_csv("debt.csv")
        debt_stock = df_debt[df_debt['Series_Code'] == "DT.DOD.DECT.CD"]
        latest_year = debt_stock["Year"].max()
        latest_debt = debt_stock[debt_stock["Year"] == latest_year]

        start_year = df_debt["Year"].min()
        end_year = df_debt["Year"].max()
          

        #KPI
        total_countries = df_countries["Country_Code"].nunique()
        total_debt_indicators = df_indicators["Series_Code"].nunique()
        external_debt_stock = latest_debt["Value"].sum()

        col1,col2,col3,col4 = st.columns(4)
        with col1:
            st.metric("Total Countries",f"{total_countries:,}")
        with col2:
            st.metric("Unique Indicators",f"{total_debt_indicators:,}")
        with col3:
            st.metric(f"External Debt Stock({end_year})",f"${external_debt_stock / 1e12:,.2f}")
        with col4:
            st.metric("Analysis Period",f"{int(start_year)} - {int(end_year)}")            

        

        table = st.selectbox("Select a table",["countries", "indicators", "debt"])

        df = run_query(f"SELECT * FROM {table} LIMIT 100;")
        st.dataframe(df, use_container_width=True)
    
    elif options == "Advanced SQL Engine":
        st.header("SQL Queries")
        
        tab1,tab2,tab3 = st.tabs(["Basic Queries","Intermediate Level","Advanced Level"])

        with tab1:            
            query = {
                     "Retrieve all distinct country names from the dataset":
                     "SELECT DISTINCT country_name FROM countries",

                     "Count the total number of countries available":
                     "SELECT COUNT(country_name) AS Total_Countries FROM countries",

                     "Find the total number of indicators present":
                     "SELECT COUNT(series_code) AS Total_Indicators FROM indicators",

                     "Display the first 10 records of the dataset":
                     "SELECT * FROM debt LIMIT 10",

                     "Calculate the total global debt":
                     """SELECT 
                        ROUND(SUM(value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt_only
                        WHERE value IS NOT NULL""",

                     "List all unique indicator names":
                     "SELECT DISTINCT Series_Code,Series_Name AS Indicators FROM indicators",

                     "Find the number of records for each country":
                     """SELECT
                        c.country_name, 
                        COUNT(*) AS record_count
                        FROM countries c  JOIN debt d
                            ON d.country_code = c.country_code
                        GROUP BY 
                            c.country_code, c.country_name
                        ORDER BY record_count DESC, c.country_name""",

                     "Display all records where debt is greater than 1 billion USD":
                     """SELECT
                            c.country_name,
                            d.series_code,
                            d.year,
                            d.value
                        FROM debt d JOIN countries c
                            ON d.country_code = c.country_code
                        WHERE d.series_code = 'DT.DOD.DECT.CD'
                            AND value > 1000000000
                        ORDER BY d.value DESC""",

                     "Find the minimum, maximum, and average debt values":
                     """SELECT
                            ROUND(MIN(value) / 1000000000, 2) AS min_usd_billion,
                            ROUND(MAX(value) / 1000000000, 2) AS max_usd_billion,
                            ROUND(AVG(value) / 1000000000, 2) AS avg_usd_billion
                            FROM debt
                            WHERE value IS NOT NULL""",

                     "Count total number of records in the dataset":
                     "SELECT COUNT(*) AS total_records FROM debt"                    
                     }
            
            selected_query = st.selectbox(
                        "Select a query",list(query.keys())
                    )
            if st.button("Execute Code",type="primary", key="btn_tab1"):
                        sql = query[selected_query]
                        try:
                            df = run_query(sql)                   
                            st.toast("Query Executed **Success !**",icon="✅")
                            st.code(query[selected_query], language="sql")
                            st.dataframe(df, use_container_width=True)
                        except Exception as e:
                            st.error(f"Error executing query: {e}")

        with tab2:             
             query2 = {
                        "Find the total debt for each country":
                        """SELECT
                            c.country_name,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN countries c
                            ON f.country_code = c.country_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            c.country_code,
                            c.country_name
                        ORDER BY total_value_usd_billion DESC""",

                        "Display the top 10 countries with the highest total debt":
                        """SELECT
                            c.country_name,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN countries c
                            ON f.country_code = c.country_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            c.country_code,
                            c.country_name
                        ORDER BY total_value_usd_billion DESC
                        LIMIT 10""",

                        "Find the average debt per country":
                        """SELECT
                            c.country_name,
                            ROUND(AVG(f.value) / 1000000000, 2) AS average_value_usd_billion
                        FROM debt f
                        JOIN countries c
                            ON f.country_code = c.country_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            c.country_code,
                            c.country_name
                        ORDER BY average_value_usd_billion DESC""",

                        "Calculate total debt for each indicator":
                        """SELECT
                            i.kpi,
                            i.series_name,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN indicators i
                            ON f.series_code = i.series_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            i.series_code,
                            i.kpi,
                            i.series_name
                        ORDER BY total_value_usd_billion DESC""",

                        "Identify the indicator contributing the highest total debt":
                        """SELECT
                            i.kpi,
                            i.series_name,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN indicators i
                            ON f.series_code = i.series_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            i.series_code,
                            i.kpi,
                            i.series_name
                        ORDER BY total_value_usd_billion DESC
                        LIMIT 1""",

                        "Find the country with the lowest total debt":
                        """SELECT
                            c.country_name,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN countries c
                            ON f.country_code = c.country_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            c.country_code,
                            c.country_name
                        ORDER BY total_value_usd_billion ASC
                        LIMIT 1""",

                        "Calculate total debt for each country and indicator combination":
                        """SELECT
                            c.country_name,
                            i.kpi,
                            ROUND(SUM(f.value) / 1000000000, 2) AS total_value_usd_billion
                        FROM debt f
                        JOIN countries c
                            ON f.country_code = c.country_code
                        JOIN indicators i
                            ON f.series_code = i.series_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                            c.country_code,
                            c.country_name,
                            i.series_code,
                            i.kpi
                        ORDER BY
                            c.country_name,
                            total_value_usd_billion DESC""",

                        "Count how many indicators each country has":
                        """SELECT
                        c.country_name,
                        COUNT(DISTINCT f.series_code) AS indicator_count
                        FROM debt f
                        JOIN countries c
                        ON f.country_code = c.country_code
                        WHERE f.value IS NOT NULL
                        GROUP BY
                        c.country_code,
                        c.country_name
                        ORDER BY indicator_count DESC,
                        c.country_name""",

                        "Display countries whose total debt is above the global average":
                        """WITH country_totals AS (
                            SELECT
                                country_code,
                                SUM(value) AS total_value
                            FROM debt
                            WHERE value IS NOT NULL
                            GROUP BY country_code
                        )
                        SELECT
                            c.country_name,
                            ROUND(ct.total_value / 1000000000, 2)
                                AS total_value_usd_billion
                        FROM country_totals ct
                        JOIN countries c
                            ON ct.country_code = c.country_code
                        WHERE ct.total_value >
                            (SELECT AVG(total_value)
                            FROM country_totals)
                        ORDER BY ct.total_value DESC""",

                        "Rank countries based on total debt (highest to lowest)":
                        """WITH country_totals AS (
                            SELECT
                                country_code,
                                SUM(value) AS total_value
                            FROM debt
                            WHERE value IS NOT NULL
                            GROUP BY country_code
                        )
                        SELECT
                            c.country_name,
                            ROUND(ct.total_value / 1000000000, 2)
                                AS total_value_usd_billion,
                            DENSE_RANK() OVER (
                                ORDER BY ct.total_value DESC
                            ) AS debt_rank
                        FROM country_totals ct
                        JOIN countries c
                            ON ct.country_code = c.country_code
                        ORDER BY debt_rank; """                                                  
                        }
             selected_query2 = st.selectbox(
                         "Select a query",list(query2.keys())
                     )
             if st.button("Execute Code",type="primary", key="btn_tab2"):
                         sql2 = query2[selected_query2]
                         try:
                             df = run_query(sql2)                   
                             st.toast("Query Executed **Success !**",icon="✅")
                             st.code(sql2, language="sql")
                             st.dataframe(df, use_container_width=True)
                         except Exception as e:
                             st.error(f"Error executing query: {e}")          

        with tab3:             
            query3 = {
                         "Find the top 5 indicators contributing most to global debt":
                         """SELECT
                                i.kpi,
                                i.series_name,
                                ROUND(SUM(f.value) / 1000000000, 2)
                                    AS total_value_usd_billion
                            FROM debt f
                            JOIN indicators i
                                ON f.series_code = i.series_code
                            WHERE f.value IS NOT NULL
                            GROUP BY
                                i.series_code,
                                i.kpi,
                                i.series_name
                            ORDER BY total_value_usd_billion DESC
                            LIMIT 5""",

                         "Calculate percentage contribution of each country to total global debt":
                         """WITH country_totals AS (
                            SELECT
                                country_code,
                                SUM(value) AS country_total
                            FROM debt
                            WHERE value IS NOT NULL
                            GROUP BY country_code
                        ),
                        global_total AS (
                            SELECT SUM(value) AS total_value
                            FROM debt
                            WHERE value IS NOT NULL
                        )
                        SELECT
                            c.country_name,
                            ROUND(ct.country_total / 1000000000, 2)
                                AS country_total_usd_billion,
                            ROUND(
                                ct.country_total / gt.total_value * 100,
                                2
                            ) AS contribution_percentage
                        FROM country_totals ct
                        CROSS JOIN global_total gt
                        JOIN countries c
                            ON ct.country_code = c.country_code
                        ORDER BY contribution_percentage DESC""",

                         "Identify the top 3 countries for each indicator based on debt":
                         """WITH country_indicator_totals AS (
                            SELECT
                                f.series_code,
                                f.country_code,
                                SUM(f.value) AS total_value
                            FROM debt f
                            WHERE f.value IS NOT NULL
                            GROUP BY
                                f.series_code,
                                f.country_code
                        ),
                        ranked AS (
                            SELECT
                                *,
                                DENSE_RANK() OVER (
                                    PARTITION BY series_code
                                    ORDER BY total_value DESC
                                ) AS indicator_rank
                            FROM country_indicator_totals
                        )
                        SELECT
                            i.kpi,
                            c.country_name,
                            ROUND(r.total_value / 1000000000, 2)
                                AS total_value_usd_billion,
                            r.indicator_rank
                        FROM ranked r
                        JOIN countries c
                            ON r.country_code = c.country_code
                        JOIN indicators i
                            ON r.series_code = i.series_code
                        WHERE indicator_rank <= 3
                        ORDER BY
                            i.kpi,
                            indicator_rank""",

                         "Find the difference between maximum and minimum debt for each country":
                         """SELECT
                                c.country_name,
                                ROUND(MAX(f.value) / 1000000000, 2)
                                    AS maximum_usd_billion,
                                ROUND(MIN(f.value) / 1000000000, 2)
                                    AS minimum_usd_billion,
                                ROUND(
                                    (MAX(f.value) - MIN(f.value))
                                    / 1000000000,
                                    2
                                ) AS difference_usd_billion
                            FROM debt f
                            JOIN countries c
                                ON f.country_code = c.country_code
                            WHERE f.value IS NOT NULL
                            GROUP BY
                                c.country_code,
                                c.country_name
                            ORDER BY difference_usd_billion DESC """,

                         "Create a view for the top 10 countries with highest debt":
                         """CREATE OR REPLACE VIEW vw_top_10_countries AS
                            SELECT
                                c.country_code,
                                c.country_name,
                                SUM(f.value) AS total_value
                            FROM debt f
                            JOIN countries c
                                ON f.country_code = c.country_code
                            WHERE f.value IS NOT NULL
                            GROUP BY
                                c.country_code,
                                c.country_name
                            ORDER BY total_value DESC
                            LIMIT 10""",

                         "Categorize countries into:High Debt,Medium Debt,Low Debt (based on thresholds)":
                         """WITH country_totals AS (
                            SELECT
                                country_code,
                                SUM(value) AS country_total
                            FROM debt
                            WHERE value IS NOT NULL
                            GROUP BY country_code
                        ),
                        global_total AS (
                            SELECT SUM(value) AS total_value
                            FROM debt
                            WHERE value IS NOT NULL
                        )
                        SELECT
                            c.country_name,
                            ROUND(ct.country_total / 1000000000, 2)
                                AS total_value_usd_billion,
                            ROUND(
                                ct.country_total / gt.total_value * 100,
                                2
                            ) AS contribution_percentage,
                            CASE
                                WHEN ct.country_total / gt.total_value >= 0.05
                                    THEN 'High Debt'
                                WHEN ct.country_total / gt.total_value >= 0.01
                                    THEN 'Medium Debt'
                                ELSE 'Low Debt'
                            END AS debt_category
                        FROM country_totals ct
                        CROSS JOIN global_total gt
                        JOIN countries c
                            ON ct.country_code = c.country_code
                        ORDER BY ct.country_total DESC""",

                         "Use window functions to calculate cumulative debt per country":
                         """ WITH annual_country_totals AS (
                                SELECT
                                    country_code,
                                    year,
                                    SUM(value) AS annual_value
                                FROM debt
                                WHERE value IS NOT NULL
                                GROUP BY
                                    country_code,
                                    year
                            )
                            SELECT
                                c.country_name,
                                a.year,
                                ROUND(a.annual_value / 1000000000, 2)
                                    AS annual_value_usd_billion,
                                ROUND(
                                    SUM(a.annual_value) OVER (
                                        PARTITION BY a.country_code
                                        ORDER BY a.year
                                        ROWS BETWEEN UNBOUNDED PRECEDING
                                                AND CURRENT ROW
                                    ) / 1000000000,
                                    2
                                ) AS cumulative_value_usd_billion
                            FROM annual_country_totals a
                            JOIN countries c
                                ON a.country_code = c.country_code
                            ORDER BY
                                c.country_name,
                                a.year""",

                         "Find indicators where average debt is higher than overall average debt":
                         """ SELECT
                                i.kpi,
                                i.series_name,
                                ROUND(AVG(f.value) / 1000000000, 2)
                                    AS avg_value_usd_billion
                            FROM debt f
                            JOIN indicators i
                                ON f.series_code = i.series_code
                            WHERE f.value IS NOT NULL
                            GROUP BY
                                i.series_code,
                                i.kpi,
                                i.series_name
                            HAVING AVG(f.value) >
                                (
                                    SELECT AVG(value)
                                    FROM debt
                                    WHERE value IS NOT NULL
                                )
                            ORDER BY avg_value_usd_billion DESC""",

                         "Identify countries contributing more than 5% of global debt":
                         """WITH country_totals AS (
                                SELECT
                                    country_code,
                                    SUM(value) AS country_total
                                FROM debt
                                WHERE value IS NOT NULL
                                GROUP BY country_code
                            ),
                            global_total AS (
                                SELECT SUM(value) AS total_value
                                FROM debt
                                WHERE value IS NOT NULL
                            )
                            SELECT
                                c.country_name,
                                ROUND(ct.country_total / 1000000000, 2)
                                    AS total_value_usd_billion,
                                ROUND(
                                    ct.country_total / gt.total_value * 100,
                                    2
                                ) AS contribution_percentage
                            FROM country_totals ct
                            CROSS JOIN global_total gt
                            JOIN countries c
                                ON ct.country_code = c.country_code
                            WHERE ct.country_total / gt.total_value > 0.05
                            ORDER BY contribution_percentage DESC """,

                         "Find the most dominant indicator (highest contribution) for each country":
                         """WITH country_indicator_totals AS (
                                SELECT
                                    country_code,
                                    series_code,
                                    SUM(value) AS total_value
                                FROM debt
                                WHERE value IS NOT NULL
                                GROUP BY
                                    country_code,
                                    series_code
                            ),
                            ranked AS (
                                SELECT
                                    *,
                                    DENSE_RANK() OVER (
                                        PARTITION BY country_code
                                        ORDER BY total_value DESC
                                    ) AS indicator_rank
                                FROM country_indicator_totals
                            )
                            SELECT
                                c.country_name,
                                i.kpi AS dominant_indicator,
                                i.series_name,
                                ROUND(r.total_value / 1000000000, 2)
                                    AS total_value_usd_billion
                            FROM ranked r
                            JOIN countries c
                                ON r.country_code = c.country_code
                            JOIN indicators i
                                ON r.series_code = i.series_code
                            WHERE r.indicator_rank = 1
                            ORDER BY r.total_value DESC """                                                  
                        }
            selected_query3 = st.selectbox(
                         "Select a query",list(query3.keys())
                     ) 
                                                        
            if st.button("Execute Code", type="primary", key="btn_tab3"):

                sql3 = query3[selected_query3]

                try:
                    if sql3.strip().upper().startswith("CREATE"):

                        conn = get_connection()

                        try:
                            cursor = conn.cursor()
                            cursor.execute(sql3)
                            conn.commit()
                        finally:
                            cursor.close()
                            conn.close()

                        st.toast("View Executed **Success !**",icon="✅")
                        st.code(sql3, language="sql")

                        # Retrieve the VIEW results
                        df = run_query("""
                            SELECT
                                country_name,
                                ROUND(total_value / 1000000000, 2)
                                    AS total_value_usd_billion
                            FROM vw_top_10_countries
                            ORDER BY total_value DESC
                        """)

                        # Display the table
                        st.dataframe(df, use_container_width=True)

                    else:
                        df = run_query(sql3)

                        st.toast("Query Executed Successfully!", icon="✅")
                        st.code(sql3, language="sql")
                        st.dataframe(df, use_container_width=True)

                except Exception as e:
                    st.error(f"Error executing query: {e}")  

    elif options == "Power BI Dashboard":
        st.header("Power BI Dashboard")
        st.write("The same data is modelled in Power BI: International_Debt_Analysis.pbix, built on the tables in powerbi_data. Setup steps are in POWERBI_GUIDE.md.")

        st.subheader("1. Overview")
        st.image("screenshots/overview.png", use_container_width=True)

        st.subheader("2. Country Analysis")
        st.image("screenshots/country analysis.png", use_container_width=True)

        st.subheader("3. Regional and Income group Analysis")
        st.image("screenshots/regional income group analysis.png", use_container_width=True)

        st.subheader("4. Insights")
        st.image("screenshots/insight and reporting.png", use_container_width=True)

        dashboard_info = pd.DataFrame({
                        "Page": [
                            "Overview",
                            "Country Analysis",
                            "Regional and Income Group Analysis",
                            "Insights"
                        ],
                        "What it shows": [
                            "KPIs and debt overview",
                            "Country-wise debt analysis and comparisons",
                            "Regional and income-group debt analysis",
                            "Key findings and insights"
                        ]
                    })

        st.dataframe(dashboard_info, hide_index=True,
                    use_container_width=True)
        
        with open("international debt analysis.pbix", "rb") as file:
            st.download_button(
            label="📥 Download the .pbix file",
            data=file,
            file_name="international debt analysis.pbix",
            mime="application/octet-stream"
    )



dashboard()