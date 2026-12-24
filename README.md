# Smart Sales Analysis System

Streamlit supermarket analytics website.

## Run locally
Install Python 3.11 or 3.12, then in this folder:
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL shown in the terminal.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload app.py, requirements.txt and sales.csv to its root.
2. Sign in at https://share.streamlit.io/ and create an app from the repository.
3. Select the branch and app.py as the entry point, then deploy.
4. Use the generated public URL to open the app.

## Features
Dashboard, product analysis, daily/weekly/monthly reports, CSV downloads, session-only inventory and simple forecasting.
Upload CSV with Date, Product, Sales columns. The included data is synthetic.
This version has no login or permanent storage. Uploaded data and inventory are not saved to a database. Do not upload sensitive data to a public deployment.
