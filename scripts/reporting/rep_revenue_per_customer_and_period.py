#!/usr/bin/env python
# coding: utf-8

# # Setup - Install Libraries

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


# # Import libraries

# In[6]:


# Import libraries
from google.cloud import bigquery
import pandas as pd
from pandas_gbq import to_gbq
import os

print('Libraries imported successfully')


# In[7]:


# Set the environment variable for Google Cloud credentials
# Place the path in which the .json file is located.

# Example (if .json is located in the same directory with the notebook)
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "at-arch-416714-6f9900ec7.json"

# -- YOUR CODE GOES BELOW THIS LINE
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] =  "C:/helpful-girder-494118-c4-b1c595855c64.json" # Edit path
# -- YOUR CODE GOES ABOVE THIS LINE


# In[8]:


# Set your Google Cloud project ID and BigQuery dataset details

# -- YOUR CODE GOES BELOW THIS

project_id = 'helpful-girder-494118-c4' # Edit with your project id
dataset_id = 'reporing_db' # Modify the necessary schema name: staging_db, reporting_db etc.
table_id = 'rep_revenue_per_customer_and_period' # Modify the necessary table name: stg_customer, stg_city etc.

# -- YOUR CODE GOES ABOVE THIS LINE


# # SQL Query

# In[9]:


# Create a BigQuery client
client = bigquery.Client(project=project_id)

# -- YOUR CODE GOES BELOW THIS LINE

# Define your SQL query here
query = """
CREATE OR REPLACE TABLE `helpful-girder-494118-c4.reporting_db.rep_revenue_per_customer_and_period` AS

WITH base AS (
    SELECT 
        r.customer_id,
        DATE(p.payment_date) AS payment_date,
        p.payment_amount
    FROM `helpful-girder-494118-c4.staging_db.stg_payment` p
    JOIN `helpful-girder-494118-c4.staging_db.stg_rental` r 
        ON p.rental_id = r.rental_id
    JOIN `helpful-girder-494118-c4.staging_db.stg_inventory` i 
        ON r.inventory_id = i.inventory_id
    JOIN `helpful-girder-494118-c4.staging_db.stg_film` f 
        ON i.film_id = f.film_id
    WHERE f.film_title != 'GOODFELLAS SALUTE'
)

-- DAY
SELECT
    customer_id,
    'Day' AS reporting_period,
    payment_date AS reporting_date,
    SUM(payment_amount) AS total_revenue
FROM base
GROUP BY 1,2,3

UNION ALL

-- MONTH
SELECT
    customer_id,
    'Month',
    DATE_TRUNC(payment_date, MONTH),
    SUM(payment_amount)
FROM base
GROUP BY 1,2,3

UNION ALL

-- YEAR
SELECT
    customer_id,
    'Year',
    DATE_TRUNC(payment_date, YEAR),
    SUM(payment_amount)
FROM base
GROUP BY 1,2,3;

"""

# -- YOUR CODE GOES ABOVE THIS LINE

# Execute the query and store the result in a dataframe
df = client.query(query).to_dataframe()

# Explore some records
df.head()


# # Write to BigQuery

# In[20]:





# In[10]:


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


# In[2]:


# Below line converts your i.pynb file to .py python executable file. Modify the input and output names based
# on the table you are processing.
# Example:
# ! jupyter nbconvert stg_customer.ipynb --to python

# -- YOUR CODE GOES BELOW THIS LINE

get_ipython().system('python3 -m jupyter nbconvert stg_actor.ipynb --to python')

# -- YOUR CODE GOES ABOVE THIS LINE


# In[32]:


get_ipython().system('python3 -m pip install nbconvert')


# In[1]:


get_ipython().system('python3 -m pip install nbconvert -U')


# In[ ]:




