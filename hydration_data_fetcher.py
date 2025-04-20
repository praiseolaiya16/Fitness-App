from google.cloud import bigquery
import datetime
import uuid
import pytz

def get_user_hydration_data(user_id):
    """
    Retrieves the user's hydration data from BigQuery.
    
    Args:
        user_id (str): The user ID to fetch data for
        
    Returns:
        dict: A dictionary containing hydration data
    """
    client = bigquery.Client()
    
    # Get today's date in UTC
    utc_now = datetime.datetime.now(pytz.UTC)
    today = utc_now.date()
    
    # Query for today's water intake by hour
    today_hourly_query = """
    SELECT 
        entry_hour, 
        SUM(amount_ml) as total_amount
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    AND entry_date = @today
    GROUP BY entry_hour
    ORDER BY entry_hour
    """
    
    today_hourly_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    today_hourly_result = client.query(today_hourly_query, job_config=today_hourly_config).result()
    
    # Convert hourly data to the format needed for our chart
    hourly_consumption = []
    for hour in range(6, 24):  # 6am to 11pm
        hour_data = {"hour": f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}", "amount": 0}
        hourly_consumption.append(hour_data)
    
    # Fill in actual data from query results
    for row in today_hourly_result:
        hour = row.entry_hour
        if 6 <= hour < 24:  # Only include hours between 6am and 11pm
            index = hour - 6  # Adjust to 0-based index starting from 6am
            hourly_consumption[index]["amount"] = row.total_amount
    
    # Query for today's total intake
    today_total_query = """
    SELECT 
        SUM(amount_ml) as total_amount,
        MAX(daily_goal_ml) as goal_amount
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    AND entry_date = @today
    """
    
    today_total_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    today_total_result = client.query(today_total_query, job_config=today_total_config).result()
    today_rows = list(today_total_result)
    today_intake = today_rows[0].total_amount if today_rows and today_rows[0].total_amount else 0
    today_goal = today_rows[0].goal_amount if today_rows and today_rows[0].goal_amount else 2500
    
    # Query for daily average (last 7 days)
    daily_avg_query = """
    SELECT 
        AVG(daily_total) as avg_amount,
        MAX(daily_goal_ml) as goal_amount
    FROM (
        SELECT 
            entry_date, 
            SUM(amount_ml) as daily_total,
            MAX(daily_goal_ml) as daily_goal_ml
        FROM `section-a6-dream-team.ISE.HydrationTracking`
        WHERE user_id = @userId
        AND entry_date BETWEEN DATE_SUB(@today, INTERVAL 6 DAY) AND @today
        GROUP BY entry_date
    )
    """
    
    daily_avg_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    daily_avg_result = client.query(daily_avg_query, job_config=daily_avg_config).result()
    daily_avg_rows = list(daily_avg_result)
    daily_intake = int(daily_avg_rows[0].avg_amount) if daily_avg_rows and daily_avg_rows[0].avg_amount else 0
    daily_goal = daily_avg_rows[0].goal_amount if daily_avg_rows and daily_avg_rows[0].goal_amount else 2500
    
    # Query for last 7 day total
    weekly_query = """
    SELECT 
        SUM(amount_ml) as total_amount,
        MAX(daily_goal_ml) * 7 as goal_amount
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    AND entry_date BETWEEN DATE_SUB(@today, INTERVAL 6 DAY) AND @today
    """
    
    weekly_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    weekly_result = client.query(weekly_query, job_config=weekly_config).result()
    weekly_rows = list(weekly_result)
    weekly_intake = weekly_rows[0].total_amount if weekly_rows and weekly_rows[0].total_amount else 0
    weekly_goal = weekly_rows[0].goal_amount if weekly_rows and weekly_rows[0].goal_amount else 17500
    
    # Query for today's drink log entries
    log_query = """
    SELECT 
        timestamp,
        amount_ml
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    AND entry_date = @today
    ORDER BY timestamp DESC
    """
    
    log_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    log_result = client.query(log_query, job_config=log_config).result()
    drink_log = []
    for row in log_result:
        local_time = row.timestamp.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        time_str = local_time.strftime('%I:%M %p').lower().lstrip('0')
        drink_log.append({
            "amount": row.amount_ml,
            "time": time_str
        })
    
    # Construct the response
    hydration_data = {
        "today_intake": int(today_intake),
        "today_goal": int(today_goal),
        "daily_intake": int(daily_intake),
        "daily_goal": int(daily_goal),
        "average_intake": int(daily_intake),  # Same as daily for simplicity
        "average_goal": int(daily_goal),
        "week_intake": int(weekly_intake),
        "week_goal": int(weekly_goal),
        "drink_log": drink_log,
        "hourly_consumption": hourly_consumption
    }
    
    return hydration_data

def add_water_entry(user_id, amount_ml):
    """
    Add a water entry to the BigQuery database
    
    Args:
        user_id (str): The user ID
        amount_ml (int): Amount of water in milliliters
        
    Returns:
        bool: True if successful, False otherwise
    """
    client = bigquery.Client()
    table_id = "section-a6-dream-team.ISE.HydrationTracking"
    
    # Get current timestamp in UTC
    now = datetime.datetime.now(pytz.UTC)
    
    # Extract date and hour components
    entry_date = now.date()
    entry_hour = now.hour
    
    # Get the current goal amount from an existing entry or use default
    goal_query = """
    SELECT MAX(daily_goal_ml) as goal_amount
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    """
    
    goal_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id)
        ]
    )
    
    goal_result = client.query(goal_query, job_config=goal_config).result()
    goal_rows = list(goal_result)
    daily_goal_ml = goal_rows[0].goal_amount if goal_rows and goal_rows[0].goal_amount else 2500
    
    # Prepare row for insertion
    row_to_insert = {
        "user_id": user_id,
        "entry_date": entry_date.isoformat(),
        "entry_hour": entry_hour,
        "timestamp": now.isoformat(),
        "amount_ml": amount_ml,
        "daily_goal_ml": daily_goal_ml
    }
    
    # Insert the row
    errors = client.insert_rows_json(table_id, [row_to_insert])
    
    if errors:
        print(f"Errors occurred while inserting row: {errors}")
        return False
    
    return True

def get_total_hydration_today(user_id):
    """
    Get the total amount of water consumed today
    
    Args:
        user_id (str): The user ID
        
    Returns:
        int: Total amount in milliliters
    """
    client = bigquery.Client()
    
    # Get today's date
    today = datetime.datetime.now(pytz.UTC).date()
    
    # Query for today's total
    query = """
    SELECT SUM(amount_ml) as total_amount
    FROM `section-a6-dream-team.ISE.HydrationTracking`
    WHERE user_id = @userId
    AND entry_date = @today
    """
    
    query_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today)
        ]
    )
    
    result = client.query(query, job_config=query_config).result()
    rows = list(result)
    
    total = rows[0].total_amount if rows and rows[0].total_amount else 0
    return int(total)

def update_daily_goal(user_id, new_goal_ml):
    """
    Update the daily goal for a user
    
    Args:
        user_id (str): The user ID
        new_goal_ml (int): New daily goal in milliliters
        
    Returns:
        bool: True if successful, False otherwise
    """
    client = bigquery.Client()
    
    # Get today's date
    today = datetime.datetime.now(pytz.UTC).date()
    
    # Update all entries for today with the new goal
    query = """
    UPDATE `section-a6-dream-team.ISE.HydrationTracking`
    SET daily_goal_ml = @newGoal
    WHERE user_id = @userId
    AND entry_date = @today
    """
    
    query_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("userId", "STRING", user_id),
            bigquery.ScalarQueryParameter("today", "DATE", today),
            bigquery.ScalarQueryParameter("newGoal", "INTEGER", new_goal_ml)
        ]
    )
    
    query_job = client.query(query, job_config=query_config)
    query_job.result()  # Wait for the query to complete
    
    return True