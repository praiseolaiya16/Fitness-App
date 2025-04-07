#############################################################################
# data_fetcher.py
#
# This file contains functions to fetch data needed for the app.
#
# You will re-write these functions in Unit 3, and are welcome to alter the
# data returned in the meantime. We will replace this file with other data when
# testing earlier units.
#############################################################################
from google.cloud import bigquery
from google.cloud.bigquery import QueryJobConfig
from google.cloud.bigquery import ScalarQueryParameter
from vertexai import generative_models
from vertexai.generative_models import GenerativeModel
import vertexai
import random
import pandas as pd
import os


users = {
    'user1': {
        'full_name': 'Remi',
        'username': 'remi_the_rems',
        'date_of_birth': '1990-01-01',
        'profile_image': 'https://upload.wikimedia.org/wikipedia/commons/c/c8/Puma_shoes.jpg',
        'friends': ['user2', 'user3', 'user4'],
    },
    'user2': {
        'full_name': 'Blake',
        'username': 'blake',
        'date_of_birth': '1990-01-01',
        'profile_image': 'https://media.istockphoto.com/id/1277242852/photo/holding-weight-and-sitting.jpg?s=2048x2048&w=is&k=20&c=d0xsKp-TW7fgBGzkoP3XBU8s1kOtOWbCKgL6Xu0jnhM=',
        'friends': ['user1'],
    },
    'user3': {
        'full_name': 'Jordan',
        'username': 'jordanjordanjordan',
        'date_of_birth': '1990-01-01',
        'profile_image': 'https://upload.wikimedia.org/wikipedia/commons/c/c8/Puma_shoes.jpg',
        'friends': ['user1', 'user4'],
    },
    'user4': {
        'full_name': 'Gemmy',
        'username': 'gems',
        'date_of_birth': '1990-01-01',
        'profile_image': 'https://upload.wikimedia.org/wikipedia/commons/c/c8/Puma_shoes.jpg',
        'friends': ['user1', 'user3'],
    },
}


def get_user_sensor_data(user_id, workout_id):
    """Returns a list of timestampped information for a given workout.
    Args: 
        user_id(str): the ID of the user
        workout_id(str): the ID of the workout
    Returns:
        list: A list of sensor data from the workout. Each item in the lis is a dictionary with keys
        sensor_type, timestamp, data, units 
    """
    client = bigquery.Client(project='section-a6-dream-team')

    query="""
    SELECT
        st.Name AS sensor_type,
        sd.Timestamp AS timestamp,
        sd.SensorValue AS data,
        st.Units AS units
    FROM
        `section-a6-dream-team.ISE.SensorData` sd
    JOIN
        `section-a6-dream-team.ISE.SensorTypes` st ON sd.SensorId = st.SensorId
    JOIN
        `section-a6-dream-team.ISE.Workouts` w ON sd.WorkoutID = w.WorkoutID
    WHERE
        w.UserId = @userId AND
        sd.WorkoutID = @workoutId
    ORDER BY
        sd.Timestamp
    """

    job_config = QueryJobConfig (
        query_parameters = [
            ScalarQueryParameter("userId", "STRING", user_id),
            ScalarQueryParameter("workoutId", "STRING", workout_id)
        ]
    )

    query_job = client.query(query, job_config=job_config)

    sensor_data = []
    for row in query_job:
        timestamp_str = row.timestamp.strftime("%Y-%m-%d %H:%M:%S") if hasattr(row.timestamp, "strftime") else str(row.timestamp) # ClaudeAI added this portion
        
        sensor_reading = {
            'sensor_type': row.sensor_type,
            'timestamp': timestamp_str,
            'data': float(row.data),
            'units': row.units
        }
        sensor_data.append(sensor_reading)

    return sensor_data
   
    
def get_user_workouts(user_id: str) -> list:
    """
    Retrieves a list of workouts for the given user from BigQuery,
    along with the corresponding user information and any posts
    associated with that user.

    Each workout is represented as a dictionary with the following keys:
      - workout_id
      - start_timestamp
      - end_timestamp
      - start_lat_lng (a tuple: (lat, lng))
      - end_lat_lng (a tuple: (lat, lng))
      - distance
      - steps
      - calories_burned
      - user_info (a dictionary with keys: UserId, Name, Username, ImageUrl)
      - posts (a list of dictionaries; each dictionary has keys: PostId, Timestamp, Content, ImageUrl)

    Args:
        user_id (str): The ID of the user whose workouts are being fetched.

    Returns:
        list: A list of dictionaries, each representing an enriched workout.
    """
    client = bigquery.Client(project='section-a6-dream-team')
    
    query = """
        SELECT
          w.WorkoutId AS workout_id,
          w.StartTimestamp AS start_timestamp,
          w.EndTimestamp AS end_timestamp,
          w.StartLocationLat AS start_lat,
          w.StartLocationLong AS start_long,
          w.EndLocationLat AS end_lat,
          w.EndLocationLong AS end_long,
          w.TotalDistance AS distance,
          w.TotalSteps AS steps,
          w.CaloriesBurned AS calories_burned,
          (
            SELECT AS STRUCT
              u.UserId,
              u.Name,   
              u.Username,
              u.ImageUrl
            FROM `section-a6-dream-team.ISE.Users` u
            WHERE u.UserId = w.UserId
          ) AS user_info,
          (
            SELECT ARRAY_AGG(STRUCT(
              p.PostId,
              p.Timestamp,
              p.Content,
              p.ImageUrl
            ))
            FROM `section-a6-dream-team.ISE.Posts` p
            WHERE p.AuthorId = w.UserId
          ) AS posts
        FROM `section-a6-dream-team.ISE.Workouts` w
        WHERE w.UserId = @user_id
        ORDER BY w.StartTimestamp DESC
    """

    job_config = QueryJobConfig(
        query_parameters=[
            ScalarQueryParameter("user_id", "STRING", user_id)
        ]
    )

    query_job = client.query(query, job_config=job_config)
    results = query_job.result()

    workouts = []
    for row in results:
        start_ts = row.start_timestamp.strftime("%Y-%m-%d %H:%M:%S") if hasattr(row.start_timestamp, "strftime") else str(row.start_timestamp)
        end_ts = row.end_timestamp.strftime("%Y-%m-%d %H:%M:%S") if hasattr(row.end_timestamp, "strftime") else str(row.end_timestamp)

        workout = {
            "workout_id": row.workout_id,
            "start_timestamp": start_ts,
            "end_timestamp": end_ts,
            "start_lat_lng": (row.start_lat, row.start_long),
            "end_lat_lng": (row.end_lat, row.end_long),
            "distance": row.distance,
            "steps": row.steps,
            "calories_burned": row.calories_burned,
            "user_info": {
                "UserId": row.user_info["UserId"],
                "Name": row.user_info["Name"],
                "Username": row.user_info["Username"],
                "ImageUrl": row.user_info["ImageUrl"]
            } if row.user_info is not None else None,
            "posts": []
        }
        if row.posts is not None:
            for post in row.posts:
                post_ts = post["Timestamp"].strftime("%Y-%m-%d %H:%M:%S") if hasattr(post["Timestamp"], "strftime") else str(post["Timestamp"])
                workout["posts"].append({
                    "PostId": post["PostId"],
                    "Timestamp": post_ts,
                    "Content": post["Content"],
                    "ImageUrl": post["ImageUrl"]
                })
        workouts.append(workout)

    return workouts

def get_user_profile(user_id):
    """
    Returns information about the given user from BigQuery.
    
    Args: 
        user_id (str): The ID of the user to retrieve
        
    Returns:
        dict: A dictionary with the keys full_name, username, date_of_birth, 
              profile_image, and friends (containing a list of friend user_ids)
    """
    try:
        client = bigquery.Client(project='section-a6-dream-team')
        
        user_query = """
            SELECT 
                UserId,
                Name,
                Username,
                ImageUrl,
                DateOfBirth
            FROM 
                `section-a6-dream-team.ISE.Users`
            WHERE 
                UserId = @user_id
        """
        
        job_config = bigquery.QueryJobConfig(
            query_parameters=[bigquery.ScalarQueryParameter("user_id", "STRING", user_id)]
        )
        
        query_job = client.query(user_query, job_config=job_config)
        results = query_job.result()
        
        user_data = None
        for row in results:
            user_data = {
                "full_name": row.Name,
                "username": row.Username,
                "date_of_birth": row.DateOfBirth.strftime("%Y-%m-%d") if hasattr(row.DateOfBirth, "strftime") else str(row.DateOfBirth),
                "profile_image": row.ImageUrl if row.ImageUrl else "https://via.placeholder.com/40",
                "friends": []  
            }
            break
        
        if not user_data:
            raise ValueError(f'User {user_id} not found.')
        
        friends_query = """
            SELECT 
                CASE
                    WHEN UserId1 = @user_id THEN UserId2
                    ELSE UserId1
                END AS FriendId
            FROM 
                `section-a6-dream-team.ISE.Friends`
            WHERE 
                UserId1 = @user_id OR UserId2 = @user_id
        """
        
        friends_job = client.query(friends_query, job_config=job_config)
        friends_results = friends_job.result()
        
        for friend in friends_results:
            user_data["friends"].append(friend.FriendId)
        
        return user_data
        
    except Exception as e:
        print(f"Error retrieving user profile: {e}")
        if 'users' in globals() and user_id in users:
            return users[user_id]
        else:
            return {
                "full_name": "Unknown User",
                "username": "unknown",
                "date_of_birth": "1990-01-01",
                "profile_image": "https://via.placeholder.com/40",
                "friends": []
            }

def get_user_posts(user_id):
    """
    Returns a list of a user's posts from BigQuery.
    """
    client = bigquery.Client(project='section-a6-dream-team')

    query = """
        SELECT PostId, AuthorId, Timestamp, Content, ImageUrl
        FROM section-a6-dream-team.ISE.Posts
        WHERE AuthorId = @user_id
        ORDER BY Timestamp DESC
        LIMIT 100
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("user_id", "STRING", user_id)
        ]
    )

    query_job = client.query(query, job_config=job_config)
    results = query_job.result()

    posts = []

    for row in results:
        post_user_id = row.AuthorId  
        user_profile = get_user_profile(post_user_id) 
        
        posts.append({
            'post_id': row.PostId,
            'user_id': post_user_id,
            'timestamp': row.Timestamp.strftime("%b %d, %Y %I:%M %p") if row.Timestamp else None,
            'content': row.Content,
            'image': row.ImageUrl,
            'username': user_profile.get('full_name', 'Unknown User'),
            'user_image': user_profile.get('profile_image', 'https://via.placeholder.com/40'),
        })

    return posts



def insert_post(post_id, user_id, timestamp, content, image_url=None):
    """
    Insert a new post into BigQuery database
    
    Parameters:
    -----------
    post_id : str
        Unique identifier for the post
    user_id : str
        ID of the user creating the post
    timestamp : str
        ISO format timestamp of when the post was created
    content : str
        Text content of the post
    image_url : str, optional
        URL to an image to include with the post
    
    Returns:
    --------
    bool
        True if successful, False otherwise
    """
    try:
        row = {
            "PostId": post_id,
            "AuthorId": user_id,
            "Timestamp": timestamp,
            "ImageUrl": image_url,
            "Content": content
        }
        

        rows_to_insert = [row]
        table_ref = client.dataset("your-dataset").table("Posts")
        errors = client.insert_rows_json(table_ref, rows_to_insert)
        
        if errors == []:
            print(f"Successfully inserted post: {post_id}")
            return True
        else:
            print(f"Errors occurred while inserting post: {errors}")
            return False
            
    except Exception as e:
        print(f"Error inserting post: {e}")
        return False

def get_genai_advice(user_id):
    """Generates advice and motivation for the user based on their workout data.
    
    Args:
        user_id: The ID of the user to generate advice for
        
    Returns:
        A dictionary with keys: advice_id, timestamp, content, and image
    """
    import datetime
    import random
    
    try:
        # Get user profile for personalization
        user_profile = get_user_profile(user_id)
        user_name = user_profile.get('full_name', 'user')
        
        # Get the user's workout data
        workouts = get_user_workouts(user_id)
        
        if workouts:
            # Extract workout metrics for personalized advice
            total_steps = sum(workout.get('steps', 0) for workout in workouts) #Line generated by Gemini
            total_distance = sum(workout.get('distance', 0) for workout in workouts) #Line generated by Gemini
            total_calories = sum(workout.get('calories_burned', 0) for workout in workouts) #Line generated by Gemini
            
            # Get most recent workout for specific advice
            latest_workout = max(workouts, key=lambda w: w.get('end_timestamp', '')) if workouts else None #Line generated by Gemini
            
            # Initialize Vertex AI
            vertexai.init(project="section-a6-dream-team", location="us-central1")
            
            # Create the model
            model = GenerativeModel("gemini-1.0-pro")
            
            # Personalized prompt using workout data
            prompt = f"""Generate a 2 sentence, motivational fitness tip for {user_name}. 
            Their recent workout stats:
            - Total steps: {total_steps}
            - Total distance: {total_distance} miles
            - Calories burned: {total_calories}
            
            Their latest workout had {latest_workout.get('steps', 0)} steps and burned {latest_workout.get('calories_burned', 0)} calories.
            
            Keep it to 2-3 sentences. Make it encouraging, personalized, and reference their specific workout data.
            Use their name in the advice, and make sure to mention one of their metrics in a positive light."""
            
            # Generate the advice
            response = model.generate_content(prompt)
            advice_content = response.text.strip()
            
        else:
            # No workout data available, fallback to generic advice
            vertexai.init(project="section-a6-dream-team", location="us-central1")
            model = GenerativeModel("gemini-1.0-pro")
            prompt = f"Generate a short, motivational fitness tip for {user_name} who is just starting their fitness journey. Keep it to 1-2 sentences and make it encouraging."
            response = model.generate_content(prompt)
            advice_content = response.text.strip()
            
    except Exception as e:
        # Fallback advice in case of API errors
        fallback_message = "Keep up the good work on your fitness journey! Your dedication is inspiring."

        advice_content = fallback_message
    
    # Generate a timestamp for the advice
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') 
    
    # Only include image ~70% of the time
    include_image = random.random() < 0.7
    
    # Fitness motivation images
    fitness_images = [
        "https://images.unsplash.com/photo-1552508744-1696d4464960?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8bW90aXZhdGlvbnxlbnwwfHwwfHx8MA%3D%3D",
        "https://plus.unsplash.com/premium_photo-1687067885966-d755107af021?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NXx8bW90aXZhdGlvbnxlbnwwfHwwfHx8MA%3D%3D",
        "https://images.unsplash.com/photo-1605514449459-5a9cfa0b9955?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8OHx8bW90aXZhdGlvbnxlbnwwfHwwfHx8MA%3D%3D",
        "https://images.unsplash.com/photo-1497561813398-8fcc7a37b567?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mjd8fG1vdGl2YXRpb258ZW58MHx8MHx8fDA%3D"
    ]
    
    # Create and return the advice dictionary
    return {
        "advice_id": f"advice_{user_id}_{int(datetime.datetime.now().timestamp())}",
        "timestamp": timestamp,
        "content": advice_content,
        "image": random.choice(fitness_images) if include_image else None
    }
