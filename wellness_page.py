import streamlit as st
import pandas as pd
import datetime
import uuid
from data_fetcher import get_user_profile
from google.cloud import bigquery
import pytz

# Use April 18, 2025 as the default date since we have data for it
DEFAULT_DATE = datetime.date(2025, 4, 18)

def add_water_entry(user_id, amount_ml, entry_date, entry_hour=None):
    """
    Add a water entry to the database for a specific date
    
    Args:
        user_id (str): The user ID
        amount_ml (int): Amount of water in milliliters
        entry_date (date): The date for the entry
        entry_hour (int, optional): Specific hour for the entry. Defaults to current hour.
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        client = bigquery.Client(project='section-a6-dream-team')
        table_id = "section-a6-dream-team.ISE.HydrationTracking"
        
        # Get current timestamp
        now = datetime.datetime.now(pytz.UTC)
        
        # Use provided entry hour or current hour
        if entry_hour is None:
            entry_hour = now.hour
        
        # Create a timestamp for the entry date and hour
        entry_timestamp = datetime.datetime.combine(
            entry_date, 
            datetime.time(hour=entry_hour, minute=30)
        )
        
        # Convert to UTC timezone
        entry_timestamp = pytz.timezone('UTC').localize(entry_timestamp)
        
        # Default goal value
        daily_goal_ml = 2500
        
        # Insert row
        row = {
            "user_id": user_id,
            "entry_date": entry_date.isoformat(),
            "entry_hour": entry_hour,
            "timestamp": entry_timestamp.isoformat(),
            "amount_ml": amount_ml,
            "daily_goal_ml": daily_goal_ml
        }
        
        errors = client.insert_rows_json(table_id, [row])
        
        if errors:
            st.error(f"Errors inserting row: {errors}")
            return False
        
        return True
    
    except Exception as e:
        st.error(f"Error adding water entry: {str(e)}")
        return False

def get_user_hydration_data(user_id, query_date=DEFAULT_DATE):
    """
    Retrieves the user's hydration data from BigQuery.
    
    Args:
        user_id (str): The user ID to fetch data for
        query_date (date): The date to fetch data for
        
    Returns:
        dict: A dictionary containing hydration data
    """
    try:
        client = bigquery.Client(project='section-a6-dream-team')
        
        # Today's total intake
        today_query = """
        SELECT SUM(amount_ml) as total_amount, MAX(daily_goal_ml) as goal_amount
        FROM `section-a6-dream-team.ISE.HydrationTracking`
        WHERE user_id = @userId AND entry_date = @queryDate
        """
        
        today_job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("userId", "STRING", user_id),
                bigquery.ScalarQueryParameter("queryDate", "DATE", query_date)
            ]
        )
        
        today_result = client.query(today_query, job_config=today_job_config).result()
        today_rows = list(today_result)
        today_intake = today_rows[0].total_amount if today_rows and today_rows[0].total_amount else 0
        today_goal = today_rows[0].goal_amount if today_rows and today_rows[0].goal_amount else 2500
        
        # Calculate the date 6 days before the query date
        six_days_ago = query_date - datetime.timedelta(days=6)
        
        # Daily average (last 7 days)
        daily_query = """
        SELECT AVG(daily_total) as avg_amount, MAX(daily_goal_ml) as goal_amount
        FROM (
            SELECT entry_date, SUM(amount_ml) as daily_total, MAX(daily_goal_ml) as daily_goal_ml
            FROM `section-a6-dream-team.ISE.HydrationTracking`
            WHERE user_id = @userId AND entry_date BETWEEN @startDate AND @endDate
            GROUP BY entry_date
        )
        """
        
        daily_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("userId", "STRING", user_id),
                bigquery.ScalarQueryParameter("startDate", "DATE", six_days_ago),
                bigquery.ScalarQueryParameter("endDate", "DATE", query_date)
            ]
        )
        
        daily_result = client.query(daily_query, job_config=daily_config).result()
        daily_rows = list(daily_result)
        daily_intake = int(daily_rows[0].avg_amount) if daily_rows and daily_rows[0].avg_amount else 0
        daily_goal = daily_rows[0].goal_amount if daily_rows and daily_rows[0].goal_amount else 2500
        
        # Weekly total
        week_query = """
        SELECT SUM(amount_ml) as total_amount, MAX(daily_goal_ml) * 7 as goal_amount
        FROM `section-a6-dream-team.ISE.HydrationTracking`
        WHERE user_id = @userId AND entry_date BETWEEN @startDate AND @endDate
        """
        
        week_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("userId", "STRING", user_id),
                bigquery.ScalarQueryParameter("startDate", "DATE", six_days_ago),
                bigquery.ScalarQueryParameter("endDate", "DATE", query_date)
            ]
        )
        
        week_result = client.query(week_query, job_config=week_config).result()
        week_rows = list(week_result)
        week_intake = week_rows[0].total_amount if week_rows and week_rows[0].total_amount else 0
        week_goal = week_rows[0].goal_amount if week_rows and week_rows[0].goal_amount else 17500
        
        # Today's drink log
        log_query = """
        SELECT timestamp, amount_ml, entry_hour
        FROM `section-a6-dream-team.ISE.HydrationTracking`
        WHERE user_id = @userId AND entry_date = @queryDate
        ORDER BY timestamp DESC
        """
        
        log_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("userId", "STRING", user_id),
                bigquery.ScalarQueryParameter("queryDate", "DATE", query_date)
            ]
        )
        
        log_result = client.query(log_query, job_config=log_config).result()
        drink_log = []
        
        for row in log_result:
            # Format timestamp - handle timezone if present
            if hasattr(row.timestamp, "strftime"):
                if hasattr(row.timestamp, "astimezone"):
                    # It's a timezone-aware datetime
                    local_time = row.timestamp.astimezone(datetime.timezone.utc).replace(tzinfo=None)
                else:
                    # It's a naive datetime
                    local_time = row.timestamp
                time_str = local_time.strftime('%I:%M %p').lower().lstrip('0')
            else:
                # It's not a datetime object
                time_str = str(row.timestamp)
            
            drink_log.append({
                "amount": row.amount_ml,
                "time": time_str,
                "hour": row.entry_hour
            })
        
        # Hourly consumption
        hourly_query = """
        SELECT entry_hour, SUM(amount_ml) as total_amount
        FROM `section-a6-dream-team.ISE.HydrationTracking`
        WHERE user_id = @userId AND entry_date = @queryDate
        GROUP BY entry_hour
        ORDER BY entry_hour
        """
        
        hourly_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("userId", "STRING", user_id),
                bigquery.ScalarQueryParameter("queryDate", "DATE", query_date)
            ]
        )
        
        hourly_result = client.query(hourly_query, job_config=hourly_config).result()
        
        # Initialize hourly consumption array
        hourly_consumption = []
        for hour in range(6, 24):
            hour_data = {"hour": f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}", "amount": 0, "hour_value": hour}
            hourly_consumption.append(hour_data)
        
        # Fill in the data
        for row in hourly_result:
            hour = row.entry_hour
            if 6 <= hour < 24:
                index = hour - 6
                hourly_consumption[index]["amount"] = row.total_amount
        
        # Return the data
        return {
            "today_intake": int(today_intake),
            "today_goal": int(today_goal),
            "daily_intake": int(daily_intake),
            "daily_goal": int(daily_goal),
            "average_intake": int(daily_intake),
            "average_goal": int(daily_goal),
            "week_intake": int(week_intake),
            "week_goal": int(week_goal),
            "drink_log": drink_log,
            "hourly_consumption": hourly_consumption,
            "query_date": query_date.strftime("%Y-%m-%d")
        }
    
    except Exception as e:
        st.error(f"Error fetching hydration data: {str(e)}")
        # Return mock data if there's an error
        return {
            "today_intake": 0,
            "today_goal": 2500,
            "daily_intake": 0,
            "daily_goal": 2500,
            "average_intake": 0,
            "average_goal": 2500,
            "week_intake": 0,
            "week_goal": 17500,
            "drink_log": [],
            "hourly_consumption": [{"hour": f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}", "amount": 0, "hour_value": hour} for hour in range(6, 24)],
            "query_date": query_date.strftime("%Y-%m-%d")
        }

def get_sleep_data(user_id):
    """
    Mock sleep data function - would be replaced with actual BigQuery fetch
    """
    return {
        "hours": 6,
        "minutes": 41,
        "comparison": "21min more than yesterday",
        "in_bed": "10:00 PM",
        "wake_up": "06:30 AM"
    }

def get_hydration_tips():
    """
    Get hydration tips - would be replaced with database fetch
    """
    return [
        {
            "fruit": "Watermelon",
            "content": "It contains 97% water in it. A good choice to stay hydrated",
            "color": "#F5A9A9",
            "icon": "🍉"
        },
        {
            "fruit": "Oranges",
            "content": "It contains 72% water in it. It's tangy nature helps with skin care.",
            "color": "#F5CF9A",
            "icon": "🍊"
        },
        {
            "fruit": "Grapes",
            "content": "It contains vitamin 'C' which helps with retaining water.",
            "color": "#D1ADDE",
            "icon": "🍇"
        },
        {
            "fruit": "Cucumber",
            "content": "It contains 96% water and is excellent for hydration.",
            "color": "#A9F5A9",
            "icon": "🥒"
        }
    ]

def wellness_page(user_id="user1"):
    """Main function to display the wellness page"""
    # Initialize selected date in session state if not already set
    if 'selected_date' not in st.session_state:
        st.session_state.selected_date = DEFAULT_DATE
    
    # Get user data
    user_profile = get_user_profile(user_id)
    hydration_data = get_user_hydration_data(user_id, st.session_state.selected_date)
    sleep_data = get_sleep_data(user_id)
    hydration_tips = get_hydration_tips()
    
    # Date selector for viewing different days
    date_col, info_col = st.columns([1, 2])
    with date_col:
        view_date = st.date_input("Select date to view:", st.session_state.selected_date, key="view_date")
        if view_date != st.session_state.selected_date:
            st.session_state.selected_date = view_date
            st.rerun()
    
    # Main layout starts here
    st.title("Hydration 💧")
    
    # Create columns for layout
    main_col, side_col = st.columns([7, 3])
    
    with main_col:
        # ... (keeping all other code the same)
        # No changes needed for the main column
        
        # Welcome message
        st.header(f"Welcome back, {user_profile['full_name']}!")
        
        # Hydration reminders
        reminder_cols = st.columns(2)
        with reminder_cols[0]:
            st.info("It's a great day to be hydrated!")
        with reminder_cols[1]:
            st.info("Don't forget to take your water bottle with you.")
        
        # Intake metrics
        st.subheader("Hydration Summary")
        metric_cols = st.columns(3)
        
        with metric_cols[0]:
            daily_percent = min(int((hydration_data["daily_intake"] / hydration_data["daily_goal"]) * 100), 100) if hydration_data["daily_goal"] > 0 else 0
            st.metric("Daily Intake", f"{hydration_data['daily_intake']} ml", f"{daily_percent}%")
        
        with metric_cols[1]:
            avg_percent = min(int((hydration_data["average_intake"] / hydration_data["average_goal"]) * 100), 100) if hydration_data["average_goal"] > 0 else 0
            st.metric("Average Intake", f"{hydration_data['average_intake']} ml", f"{avg_percent}%")
        
        with metric_cols[2]:
            week_percent = min(int((hydration_data["week_intake"] / hydration_data["week_goal"]) * 100), 100) if hydration_data["week_goal"] > 0 else 0
            st.metric("Week Intake", f"{hydration_data['week_intake']} ml", f"{week_percent}%")
        
        # Water consumption
        st.subheader("Water Consumption")
        
        # Create columns for consumption and chart
        cons_col, add_col = st.columns([3, 1])
        
        with cons_col:
            st.markdown(f"### {hydration_data['today_intake']} ml")
            
            # Convert to dataframe for charting
            hourly_df = pd.DataFrame(hydration_data["hourly_consumption"])
            st.bar_chart(hourly_df.set_index("hour")["amount"])
        
        with add_col:
            # Add water form
            st.subheader("Add Water")
            with st.form("add_water_form"):
                amount = st.number_input("Amount (ml)", min_value=50, max_value=1000, value=250, step=50)
                
                # Hour selector for adding entries at specific times
                hours = [(i, f"{i % 12 or 12} {'AM' if i < 12 else 'PM'}") for i in range(6, 22)]
                hour_options = [h[1] for h in hours]
                hour_index = st.selectbox("Time", options=hour_options, index=len(hour_options)//2)
                hour_value = hours[hour_options.index(hour_index)][0]  # Get the actual hour value (0-23)
                
                submit = st.form_submit_button("Add Entry")
                if submit:
                    # Add entry to the selected date
                    success = add_water_entry(
                        user_id=user_id,
                        amount_ml=amount,
                        entry_date=st.session_state.selected_date,
                        entry_hour=hour_value
                    )
                    
                    if success:
                        st.success(f"Added {amount}ml of water for {st.session_state.selected_date}")
                        st.rerun()
                    else:
                        st.error("Failed to add water entry")
        
        # Hydration tips
        st.subheader("Hydration Tips")
        st.caption("Consuming fruit juices keeps up the hydration level.")
        
        tip_cols = st.columns(3)
        for i, tip in enumerate(hydration_tips[:3]):
            with tip_cols[i]:
                st.markdown(f"""
                <div style="background-color: {tip['color']}; padding: 15px; border-radius: 10px;">
                    <div style="font-size: 24px;">{tip['icon']}</div>
                    <div style="font-weight: bold;">{tip['fruit']}</div>
                    <div>{tip['content']}</div>
                </div>
                """, unsafe_allow_html=True)
    
    with side_col:
        # Sleep data
        st.markdown("""
        <div style="background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
            <div style="text-align: center;">🌙</div>
            <div style="font-size: 1.8rem; font-weight: bold; text-align: center;">
                {}h {}m
            </div>
            <div style="text-align: center; color: #666; margin-bottom: 10px;">
                {}
            </div>
            <div style="display: flex; justify-content: space-between;">
                <div style="text-align: center;">
                    <div style="color: #888;">In-bed</div>
                    <div style="font-weight: bold;">{} ✓</div>
                </div>
                <div style="text-align: center;">
                    <div style="color: #888;">Wake-up</div>
                    <div style="font-weight: bold;">{} ✓</div>
                </div>
            </div>
        </div>
        """.format(
            sleep_data['hours'], 
            sleep_data['minutes'], 
            sleep_data['comparison'],
            sleep_data['in_bed'],
            sleep_data['wake_up']
        ), unsafe_allow_html=True)
        
        # Modified Sleep dashboard button to change page state
        if st.button("View Sleep Dashboard", use_container_width=True):
            # Update the page state but preserve the navigation panel
            st.session_state['page'] = "Sleep Dashboard 💤"
            st.rerun()
        
        # Intake goal
        st.markdown(f"""
        <div style="background-color: #4169E1; color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px;">
            <div style="font-size: 1.2rem; font-weight: bold; margin-bottom: 10px;">Intake Goal</div>
            <div style="font-size: 1.5rem; font-weight: bold; text-align: center;">
                {hydration_data['today_intake']}/{hydration_data['today_goal']} ml
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Drink log
        st.subheader("Drink Log")
        if hydration_data["drink_log"]:
            for entry in hydration_data["drink_log"]:
                st.markdown(f"""
                <div style="display: flex; align-items: center; margin-bottom: 8px; padding: 10px; background-color: white; border-radius: 8px; border: 1px solid #eee;">
                    <span style="color: #1E90FF; margin-right: 10px;">💧</span>
                    <span style="flex: 1; font-weight: bold;">{entry['amount']} ml</span>
                    <span style="color: #666;">{entry['time']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("No drinks recorded for this date")

if __name__ == "__main__":
    wellness_page()