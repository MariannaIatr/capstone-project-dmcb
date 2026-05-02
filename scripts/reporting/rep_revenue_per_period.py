#!/usr/bin/env python
# coding: utf-8

# # REP_REVENUE_PER_PERIOD

# # 1 INSTALL LIBRARIES

# In[ ]:


# Run the following commands once, in order to install libraries - DO NOT Uncomment this line.

# Uncomment below lines

# !pip3 install --upgrade pip
# !pip install google-cloud-bigquery
# !pip install pandas-gbq -U
# !pip install db-dtypes
# !pip install packaging --upgrade


# In[1]:


get_ipython().system('pip3 install --upgrade pip')


# In[2]:


get_ipython().system('pip install google-cloud-bigquery')


# In[3]:


get_ipython().system('pip install pandas-gbq -U')


# In[4]:


get_ipython().system('pip install db-dtypes')


# In[5]:


get_ipython().system('pip install packaging --upgrade')


# # 2 IMPORT LIBRARIES

# In[3]:


# Import libraries
from google.cloud import bigquery
import pandas as pd
from pandas_gbq import to_gbq
import os

print('Libraries imported successfully')


# In[4]:


# Set the environment variable for Google Cloud credentials
# Place the path in which the .json file is located.

# Example (if .json is located in the same directory with the notebook)
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "at-arch-416714-6f9900ec7.json"

# -- YOUR CODE GOES BELOW THIS LINE
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "C:/helpful-girder-494118-c4-b1c595855c64.json" # Edit path
# -- YOUR CODE GOES ABOVE THIS LINE


# In[5]:


# Set your Google Cloud project ID and BigQuery dataset details

# -- YOUR CODE GOES BELOW THIS

project_id = 'helpful-girder-494118-c4' # Edit with your project id
dataset_id = 'reporting_db' # Modify the necessary schema name: staging_db, reporting_db etc.
table_id = 'rep_revenue_per_period' # Modify the necessary table name: stg_customer, stg_city etc.

# -- YOUR CODE GOES ABOVE THIS LINE


# # 3 SQL QUERY

# In[6]:


# Create a BigQuery client
client = bigquery.Client(project=project_id)

# -- YOUR CODE GOES BELOW THIS LINE

# Define your SQL query here
query = """
WITH base AS (
    SELECT 
        p.payment_amount,
        p.payment_date
    FROM helpful-girder-494118-c4.staging_db.stg_payment p
    JOIN helpful-girder-494118-c4.staging_db.stg_rental r 
        ON p.rental_id = r.rental_id
    JOIN helpful-girder-494118-c4.staging_db.stg_inventory i 
        ON r.inventory_id = i.inventory_id
    JOIN helpful-girder-494118-c4.staging_db.stg_film f 
        ON i.film_id = f.film_id
    WHERE film_title != 'GOODFELLAS SALUTE'
)

, reporting_dates AS (
    SELECT *
    FROM helpful-girder-494118-c4.reporting_db.reporting_periods_table
    WHERE reporting_period IN ('Day','Month','Year')
)

, revenue_per_period AS (

    -- DAY
    SELECT
        'Day' AS reporting_period,
        DATE(payment_date) AS reporting_date,
        SUM(payment_amount) AS total_revenue
    FROM base
    GROUP BY 1,2

    UNION ALL

    -- MONTH
    SELECT
        'Month' AS reporting_period,
        DATE_TRUNC(payment_date, MONTH) AS reporting_date,
        SUM(payment_amount) AS total_revenue
    FROM base
    GROUP BY 1,2

    UNION ALL

    -- YEAR
    SELECT
        'Year' AS reporting_period,
        DATE_TRUNC(payment_date, YEAR) AS reporting_date,
        SUM(payment_amount) AS total_revenue
    FROM base
    GROUP BY 1,2
)

, final AS (

    -- DAY
    SELECT
        r.reporting_period,
        r.reporting_date,
        COALESCE(p.total_revenue, 0) AS total_revenue
    FROM reporting_dates r
    LEFT JOIN revenue_per_period p
        ON r.reporting_period = p.reporting_period
        AND r.reporting_date = p.reporting_date
    WHERE r.reporting_period = 'Day'

    UNION ALL

    -- MONTH
    SELECT
        r.reporting_period,
        r.reporting_date,
        COALESCE(p.total_revenue, 0) AS total_revenue
    FROM reporting_dates r
    LEFT JOIN revenue_per_period p
        ON r.reporting_period = p.reporting_period
        AND r.reporting_date = p.reporting_date
    WHERE r.reporting_period = 'Month'

    UNION ALL

    -- YEAR
    SELECT
        r.reporting_period,
        r.reporting_date,
        COALESCE(p.total_revenue, 0) AS total_revenue
    FROM reporting_dates r
    LEFT JOIN revenue_per_period p
        ON r.reporting_period = p.reporting_period
        AND r.reporting_date = p.reporting_date
    WHERE r.reporting_period = 'Year'
)

SELECT *
FROM final;

"""
# -- YOUR CODE GOES ABOVE THIS LINE

# Execute the query and store the result in a dataframe
df = client.query(query).to_dataframe()

# Explore some records
df.head()


# # WRITE TO BIGQUERY

# In[7]:


full_table_id = f"{project_id}.{dataset_id}.{table_id}"

def table_exists(client, full_table_id):
    try:
        client.get_table(full_table_id)
        return True
    except:
        return False

if table_exists(client, full_table_id):
    to_gbq(df, f"{dataset_id}.{table_id}", project_id=project_id, if_exists='replace')
    print("Table overwritten successfully")
else:
    to_gbq(df, f"{dataset_id}.{table_id}", project_id=project_id, if_exists='fail')
    print("Table created successfully")


# In[ ]:




