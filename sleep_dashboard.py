import streamlit as st
import pandas as pd
from google.cloud import bigquery
import matplotlib.pyplot as plt
import datetime
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta


<<<<<<< HEAD
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #4682B4;
        text-align: center;
        margin-bottom: 1rem;
        padding-bottom: 1rem;
        border-bottom: 2px solid #4682B4;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #6495ED;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }
    .metric-card {
        background-color: #F0F8FF;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #4682B4;
    }
    .metric-label {
        font-size: 1rem;
        color: #6495ED;
    }
    .insight-box {
        background-color: #F0F8FF;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #4682B4;
        margin-bottom: 1rem;
    }
    .chart-container {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 1.5rem;
    }
    .sleep-stage-pill {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: bold;
        margin-right: 0.5rem;
    }
    .deep-sleep {
        background-color: #4682B4;
        color: white;
    }
    .light-sleep {
        background-color: #87CEFA;
        color: white;
    }
    .awake {
        background-color: #B0E0E6;
        color: #4682B4;
    }
    .data-table {
        font-size: 0.9rem;
    }
    .recommendations {
        background-color: #F0F8FF;
        padding: 1rem;
        border-radius: 10px;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)
=======
def apply_sleep_dashboard_style():
    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #8A2BE2;
            text-align: center;
            margin-bottom: 1rem;
            padding-bottom: 1rem;
            border-bottom: 2px solid #8A2BE2;
        }
        .sub-header {
            font-size: 1.5rem;
            font-weight: bold;
            color: #6A5ACD;
            margin-top: 1.5rem;
            margin-bottom: 0.75rem;
        }
        .metric-card {
            background-color: #F0F8FF;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            text-align: center;
        }
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #4B0082;
        }
        .metric-label {
            font-size: 1rem;
            color: #6A5ACD;
        }
        .insight-box {
            background-color: #E6E6FA;
            padding: 1rem;
            border-radius: 10px;
            border-left: 5px solid #8A2BE2;
            margin-bottom: 1rem;
        }
        .chart-container {
            background-color: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 1.5rem;
        }
        .sleep-stage-pill {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-weight: bold;
            margin-right: 0.5rem;
        }
        .deep-sleep {
            background-color: #4B0082;
            color: white;
        }
        .light-sleep {
            background-color: #9370DB;
            color: white;
        }
        .awake {
            background-color: #D8BFD8;
            color: #4B0082;
        }
        .data-table {
            font-size: 0.9rem;
        }
        .recommendations {
            background-color: #E6E6FA;
            padding: 1rem;
            border-radius: 10px;
            margin-top: 1rem;
        }
    </style>
    """, unsafe_allow_html=True)
>>>>>>> 3ec637cca58089b842c200a0f88ef641d3fe5d9d

def fetch_sleep_data(user_id):
    """Fetch sleep data from BigQuery with additional computed fields"""
    try:
        client = bigquery.Client(project='section-a6-dream-team')
        
        query = f"""
        SELECT
            sleep_date,
            total_duration_minutes,
            deep_sleep_minutes,
            light_sleep_minutes,
            awake_minutes,
            quality_percentage
        FROM section-a6-dream-team.ISE.SleepTracking
        WHERE user_id = '{user_id}'
        ORDER BY sleep_date
        """
        
        query_job = client.query(query)
        records = []
        for row in query_job:
            record = {
                'sleep_date': row.sleep_date,
                'total_duration_minutes': float(row.total_duration_minutes),
                'deep_sleep_minutes': float(row.deep_sleep_minutes),
                'light_sleep_minutes': float(row.light_sleep_minutes),
                'awake_minutes': float(row.awake_minutes),
                'quality_percentage': float(row.quality_percentage)
            }
            records.append(record)
        
        df = pd.DataFrame(records)
        
        if df.empty:
            return pd.DataFrame()
        
        df["sleep_date"] = pd.to_datetime(df["sleep_date"])
        
        df["hours"] = df["total_duration_minutes"].astype(float) / 60
        df["hours_display"] = df["hours"].apply(lambda x: f"{int(x)}h {int((x - int(x)) * 60)}m")
        df["day_of_week"] = df["sleep_date"].dt.day_name()
        df["deep_ratio"] = df.apply(
            lambda row: (row["deep_sleep_minutes"] / row["total_duration_minutes"] * 100) 
            if row["total_duration_minutes"] > 0 else 0, 
            axis=1
        ).astype(float)
        
        df["light_ratio"] = df.apply(
            lambda row: (row["light_sleep_minutes"] / row["total_duration_minutes"] * 100) 
            if row["total_duration_minutes"] > 0 else 0, 
            axis=1
        ).astype(float)
        
        df["awake_ratio"] = df.apply(
            lambda row: (row["awake_minutes"] / row["total_duration_minutes"] * 100) 
            if row["total_duration_minutes"] > 0 else 0, 
            axis=1
        ).astype(float)
        
        # Sleep efficiency
        df["efficiency"] = df.apply(
            lambda row: ((row["deep_sleep_minutes"] + row["light_sleep_minutes"]) / row["total_duration_minutes"] * 100) 
            if row["total_duration_minutes"] > 0 else 0, 
            axis=1
        ).astype(float)
        
        if len(df) >= 7:
            df["trend"] = df["hours"].rolling(7).mean().astype(float)
        else:
            df["trend"] = df["hours"]
        
        def get_quality_label(minutes):
            if minutes >= 480:  # 8+ hours
                return "Excellent"
            elif minutes >= 420:  # 7+ hours
                return "Good"
            elif minutes >= 360:  # 6+ hours
                return "Fair"
            else:
                return "Poor"
                
        df["quality_label"] = df["total_duration_minutes"].apply(get_quality_label)
        
        return df
        
    except Exception as e:
        st.error(f"Error fetching sleep data: {str(e)}")
        return pd.DataFrame()

def display_sleep_insights(sleep_data):
    """Display insights based on sleep data analysis"""
    recent_data = sleep_data.nlargest(30, "sleep_date")  
    consistency = recent_data["hours"].std()

    if "bedtime" in recent_data.columns:
        avg_bedtime = recent_data["bedtime"].mode()[0]
    else:
        avg_bedtime = "Not available"
    

    recommended_sleep = 8  # hours
    sleep_debt = sum(recommended_sleep - hours if hours < recommended_sleep else 0 for hours in recent_data["hours"])

    if len(recent_data) >= 7:
        day_avg = recent_data.groupby("day_of_week")["hours"].mean()
        best_day = day_avg.idxmax() if not day_avg.empty else "Not enough data"
        best_day_hours = day_avg.max() if not day_avg.empty else 0
    else:
        best_day = "Not enough data"
        best_day_hours = 0
    
    insights = []

    if consistency < 0.5:
        insights.append("Your sleep schedule is very consistent, which is excellent for overall sleep health.")
    elif consistency < 1:
        insights.append("Your sleep schedule shows good consistency but could be improved for better rest.")
    else:
        insights.append("Your sleep schedule varies significantly. Consistent sleep and wake times may improve your rest quality.")
    
    if sleep_debt > 10:
        insights.append(f"You've accumulated approximately {sleep_debt:.1f} hours of sleep debt in the recent period. Consider getting more rest.")
    elif sleep_debt > 5:
        insights.append(f"You have a moderate sleep debt of {sleep_debt:.1f} hours. Try to add a little more sleep time.")
    else:
        insights.append("You're getting adequate sleep most nights. Keep up the good work!")

    if best_day != "Not enough data":
        insights.append(f"You tend to sleep best on {best_day}s ({best_day_hours:.1f} hours on average).")
    
    avg_deep_ratio = recent_data["deep_ratio"].mean()
    if avg_deep_ratio < 15:
        insights.append("Your deep sleep percentage is below ideal levels. Consider reducing stress before bedtime.")
    else:
        insights.append(f"Your deep sleep ratio of {avg_deep_ratio:.1f}% is in a healthy range.")
    
    return insights

def create_sleep_stage_donut(sleep_data):
    """Create a donut chart for sleep stages"""
    avg_deep = sleep_data["deep_ratio"].mean()
    avg_light = sleep_data["light_ratio"].mean()
    avg_awake = sleep_data["awake_ratio"].mean()

    fig = go.Figure(data=[go.Pie(
        labels=['Deep Sleep', 'Light Sleep', 'Awake'],
        values=[avg_deep, avg_light, avg_awake],
        hole=.5,
        marker_colors=['#4682B4', '#87CEFA', '#B0E0E6']
    )])
    
    fig.update_layout(
        title_text="Sleep Stage Distribution",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
        height=400,
        annotations=[
            dict(text=f"{avg_deep + avg_light:.1f}%", x=0.5, y=0.5, font_size=20, showarrow=False),
            dict(text="Sleep Efficiency", x=0.5, y=0.4, font_size=12, showarrow=False)
        ]
    )
    
    return fig

def get_sleep_recommendations(sleep_data):
    """Generate personalized sleep recommendations"""
    if sleep_data.empty:
        return ["Start tracking your sleep to get personalized recommendations"]
        
    recent_data = sleep_data.nlargest(14, "sleep_date")
    avg_sleep = recent_data["hours"].mean()
    avg_deep = recent_data["deep_ratio"].mean()
    consistency = recent_data["hours"].std()
    
    recommendations = []
    
    if avg_sleep < 6:
        recommendations.append("Your average sleep duration is significantly below recommended levels. Aim for 7-9 hours.")
    elif avg_sleep < 7:
        recommendations.append("Try to increase your sleep time by 30-60 minutes for better health benefits.")
    elif avg_sleep > 9:
        recommendations.append("Your sleep duration is above average. Excessive sleep can sometimes indicate other issues.")
    else:
        recommendations.append("Your sleep duration is within the healthy range.")

    if avg_deep < 15:
        recommendations.append("To improve deep sleep: limit screen time before bed and avoid caffeine after noon.")
    
    if consistency > 1.5:
        recommendations.append("Your sleep schedule varies considerably. Try to maintain consistent sleep and wake times.")
    
    recommendations.append("Maintain a cool, dark and quiet sleeping environment for optimal rest.")
    recommendations.append("Engage in regular physical activity, but avoid intense exercise close to bedtime.")
    
    return recommendations

def display_sleep_dashboard(user_id):
    """Main function to display the enhanced sleep dashboard"""
<<<<<<< HEAD
    st.markdown("<h1 style='text-align: center; font-weight: bold; font-size: 50px; color: #FFFFFF;'>Sleeping Beauty 🌙</h1>", unsafe_allow_html=True)
=======
    # Apply styles
    apply_sleep_dashboard_style()
    
    st.markdown('<div class="main-header">Sleep Wellness Dashboard</div>', unsafe_allow_html=True)
>>>>>>> 3ec637cca58089b842c200a0f88ef641d3fe5d9d
    
    today = datetime.date.today()
    date_col1, date_col2 = st.columns([1, 3])
    
    with date_col1:
        view_period = st.selectbox(
            "View period:",
            ["Last 7 days", "Last 30 days", "Last 90 days", "All time"],
            index=1
        )
    
    full_sleep_data = fetch_sleep_data(user_id)
    
    if full_sleep_data.empty:
        st.info("No sleep records found. Start tracking your sleep to see insights here.")
        return
    
    if view_period == "Last 7 days":
        cutoff_date = today - timedelta(days=7)
    elif view_period == "Last 30 days":
        cutoff_date = today - timedelta(days=30)
    elif view_period == "Last 90 days":
        cutoff_date = today - timedelta(days=90)
    else:
        cutoff_date = full_sleep_data["sleep_date"].min()
    
    sleep_data = full_sleep_data[full_sleep_data["sleep_date"] >= pd.Timestamp(cutoff_date)]
    latest_sleep = sleep_data.iloc[-1] if not sleep_data.empty else None
    
    main_col, side_col = st.columns([7, 3])
    
    with main_col:
        st.markdown('<div class="sub-header">Sleep Summary</div>', unsafe_allow_html=True)
        metric_cols = st.columns(4)
        
        with metric_cols[0]:
            avg_sleep = sleep_data["hours"].mean()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{avg_sleep:.1f} hrs</div>
                <div class="metric-label">Average Sleep</div>
            </div>
            """, unsafe_allow_html=True)
        
        with metric_cols[1]:
            avg_deep = sleep_data["deep_ratio"].mean()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{avg_deep:.1f}%</div>
                <div class="metric-label">Deep Sleep</div>
            </div>
            """, unsafe_allow_html=True)
        
        with metric_cols[2]:
            avg_quality = sleep_data["quality_percentage"].mean()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{avg_quality:.1f}%</div>
                <div class="metric-label">Sleep Quality</div>
            </div>
            """, unsafe_allow_html=True)
        
        with metric_cols[3]:
            consistency = sleep_data["hours"].std()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{consistency:.1f}</div>
                <div class="metric-label">Consistency Score</div>
                <div style="font-size: 0.8rem; color: #777;">Lower is better</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('<div class="sub-header">Sleep Duration Trend</div>', unsafe_allow_html=True)
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        fig = px.line(
            sleep_data, 
            x="sleep_date", 
            y="hours",
            markers=True,
            line_shape="spline",
            color_discrete_sequence=["#4682B4"]
        )
        
        if len(sleep_data) >= 7:
            fig.add_scatter(
                x=sleep_data["sleep_date"].tolist(),
                y=sleep_data["hours"].rolling(7).mean().tolist(),
                mode="lines",
                name="7-Day Average",
                line=dict(color="#1E90FF", width=2, dash="dash")
            )
        
        fig.add_shape(
            type="line",
            x0=sleep_data["sleep_date"].min(),
            y0=8,
            x1=sleep_data["sleep_date"].max(),
            y1=8,
            line=dict(color="#6495ED", width=1, dash="dot")
        )
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Sleep Duration (hours)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=300,
            margin=dict(l=40, r=40, t=40, b=40)
        )
        
        fig.add_annotation(
            x=sleep_data["sleep_date"].max(),
            y=8.1,
            text="Recommended",
            showarrow=False,
            font=dict(size=10, color="#6495ED")
        )
        
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="sub-header">Sleep Patterns</div>', unsafe_allow_html=True)
        pattern_cols = st.columns(2)
        
        with pattern_cols[0]:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            donut_fig = create_sleep_stage_donut(sleep_data)
            st.plotly_chart(donut_fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with pattern_cols[1]:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="sub-header">Sleep Insights</div>', unsafe_allow_html=True)
        insights = display_sleep_insights(sleep_data)
        
        for insight in insights:
            st.markdown(f"""
            <div class="insight-box">
                <span style="color: #4682B4;">💡</span> {insight}
            </div>
            """, unsafe_allow_html=True)
    
    with side_col:
        if latest_sleep is not None:
            try:
                latest_date = latest_sleep["sleep_date"].strftime("%b %d, %Y")
                hours = int(latest_sleep["hours"])
                minutes = int((latest_sleep["hours"] - hours) * 60)
                
                st.markdown(f"""
                <div style="background-color: #F0F8FF; padding: 15px; border-radius: 10px; margin-bottom: 20px; text-align: center;">
                    <div style="font-size: 1.2rem; color: #4682B4;">Last Recorded Sleep</div>
                    <div style="font-size: 2.2rem; font-weight: bold; color: #4682B4; margin: 10px 0;">
                        {hours}h {minutes}m
                    </div>
                    <div style="color: #333333; margin-bottom: 10px;">
                        {latest_date}
                    </div>
                    <div style="display: flex; justify-content: space-between; margin-top: 15px;">
                        <div>
                            <span class="sleep-stage-pill deep-sleep">Deep</span>
                            <div style="margin-top: 5px; color: #333333;">{int(latest_sleep["deep_sleep_minutes"])} min</div>
                        </div>
                        <div>
                            <span class="sleep-stage-pill light-sleep">Light</span>
                            <div style="margin-top: 5px; color: #333333;">{int(latest_sleep["light_sleep_minutes"])} min</div>
                        </div>
                        <div>
                            <span class="sleep-stage-pill awake">Awake</span>
                            <div style="margin-top: 5px; color: #333333;">{int(latest_sleep["awake_minutes"])} min</div>
                        </div>
                    </div>
                    <div style="margin-top: 15px; font-weight: bold; color: #4682B4;">
                        Quality: {latest_sleep["quality_percentage"]:.1f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error displaying latest sleep data: {str(e)}")
        
        st.markdown('<div class="sub-header">Recommendations</div>', unsafe_allow_html=True)
        recommendations = get_sleep_recommendations(sleep_data)
        
        for i, rec in enumerate(recommendations):
            st.markdown(f"""
            <div style="margin-bottom: 10px; padding: 10px; background-color: white; border-radius: 8px; border-left: 5px solid #4682B4;">
                <div style="font-weight: bold; color: #4682B4; margin-bottom: 5px;">Tip {i+1}</div>
                <div style="color: #333333;">{rec}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('<div class="sub-header">Sleep Statistics</div>', unsafe_allow_html=True)
        
        try:
            best_duration = float(sleep_data["hours"].max()) if not sleep_data.empty else 0
            avg_efficiency = float(sleep_data["efficiency"].mean()) if not sleep_data.empty else 0
            
            st.markdown(f"""
            <div style="background-color: #F0F8FF; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
                <div style="margin-bottom: 10px;">
                    <span style="font-weight: bold; color: #4682B4;">Best Sleep:</span> 
                    <span style="color: #333333;">{best_duration:.1f} hours</span>
                </div>
                <div style="margin-bottom: 10px;">
                    <span style="font-weight: bold; color: #4682B4;">Average Sleep Efficiency:</span> 
                    <span style="color: #333333;">{avg_efficiency:.1f}%</span>
                </div>
                <div>
                    <span style="font-weight: bold; color: #4682B4;">Records Analyzed:</span> 
                    <span style="color: #333333;">{len(sleep_data)} nights</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error displaying statistics: {str(e)}")
        
        if st.button("Export Sleep Data", use_container_width=True):
            try:
                csv = sleep_data.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name="sleep_data.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error exporting data: {str(e)}")
    with st.expander("View Historical Data Table"):
        try:
            min_date = sleep_data["sleep_date"].min().date() if not sleep_data.empty else today - timedelta(days=30)
            max_date = sleep_data["sleep_date"].max().date() if not sleep_data.empty else today
            
            date_range = st.date_input(
                "Select date range:",
                value=(min_date, max_date),
                key="date_range"
            )

            if len(date_range) == 2:
                start_date, end_date = date_range
                filtered_data = sleep_data[
                    (sleep_data["sleep_date"].dt.date >= start_date) & 
                    (sleep_data["sleep_date"].dt.date <= end_date)
                ]
            else:
                filtered_data = sleep_data

            display_cols = [
                "sleep_date", "hours_display", "deep_sleep_minutes", 
                "light_sleep_minutes", "awake_minutes", "quality_percentage"
            ]
            
            if not filtered_data.empty and all(col in filtered_data.columns for col in display_cols):
                display_data = filtered_data[display_cols].copy()
                display_data.columns = [
                    "Date", "Duration", "Deep Sleep (min)", 
                    "Light Sleep (min)", "Awake (min)", "Quality (%)"
                ]
                
                st.dataframe(display_data, use_container_width=True)
            else:
                st.info("No data available for the selected date range.")
        except Exception as e:
            st.error(f"Error displaying historical data: {str(e)}")