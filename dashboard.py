import streamlit as st
import pandas as pd  # Import pandas for DataFrame checks/handling
from app.utils import get_db_conn  # Assuming this is a context manager or returns a connection
from app.data.incidents import get_all_incidents
from app.data.datasets import get_all_datasets
from app.data.tickets import get_all_tickets
import time  # For simulated redirect/page clear

# --- Configuration and Guards ---

# Set page configuration early
st.set_page_config(
    page_title="Dashboard",
    layout="wide",  # Use wide layout for better dashboard view
    initial_sidebar_state="collapsed"
)

# Initialize session state keys if not present
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "role" not in st.session_state:
    st.session_state.role = ""

# Page guard: Check if logged in
if not st.session_state.logged_in:
    st.error("🔒 You must be logged in to view this page.")
    # Use st.rerun() instead of manipulating query params for a cleaner transition
    if st.button("Go to Login"):
        # Simulate clearing the content and directing to login page
        # In a multi-page app, this would be: st.switch_page("home.py")
        st.session_state.logged_in = False  # Ensures guard blocks the page on next run
        st.session_state.username = ""
        st.rerun()  # Reruns the script, hitting the guard again
    st.stop()


# --- Data Loading (Using Cache) ---

# Use st.cache_data for functions that fetch data from the database
# This prevents re-fetching data on every rerun (e.g., button click)
@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_data():
    """Fetches all necessary data with error handling."""
    data = {}
    try:
        # 1. Connect to DB once
        # Assuming get_db_conn handles connection pooling/management
        # Note: Database connection objects usually cannot be cached,
        # so this is outside the data caching function, or the function
        # should only fetch the *result* (DataFrame/List).
        # We'll assume the get_* functions handle their connection internally.

        data['incidents'] = get_all_incidents()
    except Exception as e:
        st.error(f"Failed to load incidents: {e}")
        data['incidents'] = pd.DataFrame()  # Return empty DataFrame on failure

    try:
        data['datasets'] = get_all_datasets()
    except Exception as e:
        st.error(f"Failed to load datasets: {e}")
        data['datasets'] = pd.DataFrame()

    try:
        data['tickets'] = get_all_tickets()
    except Exception as e:
        st.error(f"Failed to load tickets: {e}")
        data['tickets'] = pd.DataFrame()

    return data


# Load data once
data = load_data()
df_inc = data['incidents']
df_ds = data['datasets']
df_tickets = data['tickets']

# --- Dashboard Content ---

st.title("📊 Dashboard")
st.success(f"👋 Welcome, **{st.session_state.username}**!")

# KPIs
st.header("Key Performance Indicators")
col1, col2, col3 = st.columns(3)


# Helper function to safely get length for KPI
def get_count(df):
    """Returns the length of a DataFrame or 'N/A' if it's not a DataFrame."""
    return len(df) if isinstance(df, pd.DataFrame) else "N/A"


with col1:
    st.metric("Incidents", get_count(df_inc), delta=None, delta_color="normal")
    # Optional: delta could be added if you have a prior period count

with col2:
    st.metric("Datasets", get_count(df_ds), delta=None, delta_color="normal")

with col3:
    st.metric("IT Tickets", get_count(df_tickets), delta=None, delta_color="normal")

st.divider()
st.subheader("Quick Views")
colA, colB = st.columns(2)

# Check if dataframes are valid before displaying
with colA:
    st.write("Recent Incidents (Top 10)")
    if isinstance(df_inc, pd.DataFrame) and not df_inc.empty:
        st.dataframe(df_inc.head(10), use_container_width=True)
    elif isinstance(df_inc, pd.DataFrame) and df_inc.empty:
        st.info("No incident data available.")
    else:
        # Error message already shown during load_data, but good to have fallback
        st.warning("Could not display incident data.")

with colB:
    st.write("Datasets (Top 10)")
    if isinstance(df_ds, pd.DataFrame) and not df_ds.empty:
        st.dataframe(df_ds.head(10), use_container_width=True)
    elif isinstance(df_ds, pd.DataFrame) and df_ds.empty:
        st.info("No dataset data available.")
    else:
        st.warning("Could not display dataset data.")

st.divider()

# --- Logout Button ---
if st.button("🚪 Log out", type="primary"):
    # Clear session state
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

    # Clear cached data to ensure fresh load on next login
    load_data.clear()

    # Show success message and rerun to hit the login guard
    st.success("Successfully logged out. Redirecting...")
    # Add a small delay for the message to be seen
    time.sleep(1)
    st.rerun()