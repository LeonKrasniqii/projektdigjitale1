import streamlit as st
import pandas as pd
import plotly.express as px

# Load dataset
business_df = pd.read_csv('file.csv')

# Normalize columns: strip and lowercase
business_df.columns = business_df.columns.str.strip().str.lower()

st.title("Business Employment Dashboard")
st.write("Explore your employee and financial data with interactive charts and filters.")

# Summary stats
total_records = business_df.shape[0]
unique_employees = business_df['name'].nunique() if 'name' in business_df.columns else 0
average_salary = business_df['salary'].mean() if 'salary' in business_df.columns else 0
average_income = business_df['income'].mean() if 'income' in business_df.columns else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Records", total_records)
col2.metric("Unique Employees", unique_employees)
col3.metric("Average Salary", f"${average_salary:,.2f}")
col4.metric("Average Income", f"${average_income:,.2f}")

st.subheader("Dataset Preview")
st.dataframe(business_df.head())

# Sidebar filters
st.sidebar.header("Filter Data")

# Unique values for filters, with fallback
names = ["All"] + sorted(business_df['name'].dropna().unique().tolist()) if 'name' in business_df.columns else ["All"]
min_salary = int(business_df['salary'].min()) if 'salary' in business_df.columns else 0
max_salary = int(business_df['salary'].max()) if 'salary' in business_df.columns else 0

selected_name = st.sidebar.selectbox("Select Employee Name", names)
salary_filter = st.sidebar.slider("Salary Range", min_salary, max_salary, (min_salary, max_salary))

# Filter data based on sidebar input
filtered_df = business_df.copy()

if selected_name != "All" and 'name' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['name'] == selected_name]

if 'salary' in filtered_df.columns:
    filtered_df = filtered_df[(filtered_df['salary'] >= salary_filter[0]) & (filtered_df['salary'] <= salary_filter[1])]

st.subheader("Filtered Dataset Preview")
st.dataframe(filtered_df.head())

# Charts Section
st.subheader("Visualizations")

# Top 10 employees by frequency
if 'name' in filtered_df.columns:
    top_employees = filtered_df['name'].value_counts().head(10).reset_index()
    top_employees.columns = ['Employee', 'Count']
    fig1 = px.bar(top_employees, x='Employee', y='Count', title="Top 10 Employees by Frequency",
                  labels={'Count': 'Number of Records', 'Employee': 'Employee Name'},
                  color='Count', color_continuous_scale=px.colors.sequential.Plasma)
    st.plotly_chart(fig1)

# Salary distribution pie chart by employee (top 10 employees with highest avg salary)
if 'name' in filtered_df.columns and 'salary' in filtered_df.columns:
    avg_salary = filtered_df.groupby('name')['salary'].mean().sort_values(ascending=False).head(10).reset_index()
    fig2 = px.pie(avg_salary, values='salary', names='name', title="Top 10 Employees by Average Salary",
                  color_discrete_sequence=px.colors.sequential.Plasma)
    st.plotly_chart(fig2)

# Income vs Salary scatter plot
if 'salary' in filtered_df.columns and 'income' in filtered_df.columns:
    fig3 = px.scatter(filtered_df, x='salary', y='income', hover_data=['name'],
                      title="Income vs Salary Scatter Plot", color='income',
                      color_continuous_scale=px.colors.sequential.Plasma)
    st.plotly_chart(fig3)

# Add new record form in sidebar
st.sidebar.header("Add New Employee Record")
with st.sidebar.form("new_employee_form"):
    new_name = st.text_input("Name")
    new_salary = st.number_input("Salary", min_value=0,step=1,max_value = 100)
    new_income = st.number_input("Income", min_value=0,step= 1,max_value = 100)
    submit = st.form_submit_button("Add Record")

if submit:
    if new_name.strip() == "":
        st.sidebar.error("Name cannot be empty.")
    else:
        new_record = pd.DataFrame({
            'name': [new_name.strip()],
            'salary': [new_salary],
            'income': [new_income]
        })
        business_df = pd.concat([business_df, new_record], ignore_index=True)
        business_df.to_csv('file.csv', index=False)
        st.sidebar.success(f"Record for {new_name} added successfully!")
        st.experimental_rerun()  # Refresh to show updated data

