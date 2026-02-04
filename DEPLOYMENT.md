# Deployment Guide: Enterprise Sales Dashboard

This dashboard is built with **Streamlit** and can be easily deployed to the web. The recommended (and free) method is using **Streamlit Community Cloud**.

## Option 1: Deploy to Streamlit Community Cloud (Recommended)

### Prerequisites
1.  A [GitHub](https://github.com/) account.
2.  A [Streamlit Community Cloud](https://streamlit.io/cloud) account (connected to GitHub).

### Steps
1.  **Initialize Git Repository**:
    ```bash
    cd Enterprise_Sales_Dashboard
    git init
    git add .
    git commit -m "Initial commit of Sales Dashboard"
    ```
    *Note: If you have a `.gitignore`, ensure `data/sales.db` is NOT ignored if you want to deploy the static database. Alternatively, generate data on startup (advanced).*

2.  **Push to GitHub**:
    Create a new repository on GitHub and push your code.
    ```bash
    git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
    git branch -M main
    git push -u origin main
    ```

3.  **Deploy on Streamlit**:
    - Go to [share.streamlit.io](https://share.streamlit.io/).
    - Click **"New app"**.
    - Select your GitHub repository.
    - Set **"Main file path"** to `dashboard/app.py`.
    - Click **"Deploy"**.

### Data Considerations
- Since this project uses a local SQLite database (`sales.db`), the database file must be included in your GitHub repository for the deployed app to work simple mode.
- For a real-world scenario, you would connect to a cloud database (PostgreSQL, Snowflake) using `st.secrets`.

## Option 2: Run Locally (Docker)
(Optional: If you prefer containerization)

1.  **Create `Dockerfile`**:
    ```dockerfile
    FROM python:3.9-slim
    WORKDIR /app
    COPY requirements.txt .
    RUN pip install -r requirements.txt
    COPY . .
    EXPOSE 8501
    CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
    ```
2.  **Build & Run**:
    ```bash
    docker build -t sales-dashboard .
    docker run -p 8501:8501 sales-dashboard
    ```
