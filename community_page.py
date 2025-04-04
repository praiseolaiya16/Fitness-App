import streamlit as st
from google.cloud import bigquery
from datetime import datetime
import vertexai
from vertexai.generative_models import GenerativeModel

def display_community_page(user_id, user_profile, workouts_list):
    """
    Display the community home page with:
    - First 10 posts from user's friends ordered by timestamp
    - GenAI advice and encouragement
    """
    # Initialize session state for GenAI advice to avoid repeated API calls
    if "fitness_advice" not in st.session_state:
        st.session_state["fitness_advice"] = genai_advice(user_profile)
    
    # Initialize like counts in session state
    if "like_counts" not in st.session_state:
        st.session_state["like_counts"] = {}
    
    # Initialize liked status in session state
    if "liked_posts" not in st.session_state:
        st.session_state["liked_posts"] = {}
    
    # Display user profile information
    st.header(f"Hello, {user_profile.get('Name', user_id)}!")

    # Display GenAI advice 
    st.subheader("Today's Fitness Advice")
    st.info(st.session_state["fitness_advice"])
    
    if user_profile.get('ImageUrl'):
        st.image(user_profile['ImageUrl'], width=150)
    
    # Display friend posts
    st.subheader("Recent Posts from Your Friends")
    
    # Fetch posts from BigQuery
    friend_posts = get_friend_posts(user_id)
    
    if not friend_posts:
        st.info("No recent posts from your friends. Check back later!")
    else:
        # Display up to 10 most recent posts
        for post in friend_posts:
            post_id = post['PostId']
            
            # Initialize like count for this post if not already in session state 
            if post_id not in st.session_state["like_counts"]:
                st.session_state["like_counts"][post_id] = 0
            
            # Initialize liked status for this post if not already in session state 
            if post_id not in st.session_state["liked_posts"]:
                st.session_state["liked_posts"][post_id] = False
            

            with st.container():
                # Display user info and post timestamp
                col1, col2, col3 = st.columns([1,3,1.7])
                
                with col1:
                    # Add profile image CSS directly inside col1
                    st.markdown("""
                    <style>
                    .profile-image img {
                        border-radius: 50%;
                        object-fit: cover;

                    }
                    </style>
                    """, unsafe_allow_html=True)
                    
                    # Display user image with custom HTML 
                    if post.get('UserImageUrl') and post['UserImageUrl'] != 'null':
                        st.markdown(f"""
                        <div class="profile-image">
                            <img src="{post['UserImageUrl']}" width="80">
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="profile-image">
                            <img src="https://via.placeholder.com/50" width="50">
                        </div>
                        """, unsafe_allow_html=True)
                
                with col3:
                    # Display the user's actual name retrieved from the Users table
                    st.subheader(f"{post.get('Name', 'Unknown User')}")
                    st.write(f"{post['Timestamp']}")
                
                #Display User post if available
                if post.get('ImageUrl') and post['ImageUrl'] != 'null':
                    st.markdown("""
                    <style>
                    .full-width-image img {
                        width: 100%;
                        max-width: 100%;
                    }
                    </style>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div class="full-width-image">
                        <img src="{post['ImageUrl']}">
                    </div>
                    """, unsafe_allow_html=True)
                
                # Display post content if available 
                if post.get('Content') and post['Content'] != 'null':
                    st.markdown(
                        f"""
                        <div style="
                            font-family: 'Roboto', sans-serif;
                            font-size: 18px;
                            font-weight: 500;
                            padding: 8px 4px;
                            margin-top: 15px;
                            color: #FFFFFF;">
                            {post['Content']}
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                
                # Create a callback for the like button - Function generated by Claude
                def like_callback(post_id=post_id): 
                    if st.session_state["liked_posts"][post_id]:
                        # Unlike the post
                        st.session_state["like_counts"][post_id] -= 1
                        st.session_state["liked_posts"][post_id] = False
                    else:
                        # Like the post
                        st.session_state["like_counts"][post_id] += 1
                        st.session_state["liked_posts"][post_id] = True
                
                # Display the like button with correct color and count
                like_count = st.session_state["like_counts"][post_id]
                is_liked = st.session_state["liked_posts"][post_id]
                
                # Change button color based on like status
                button_text = "❤️" if is_liked else "🤍"
                st.button(
                    f"{button_text} {like_count}",
                    key=f"like_{post_id}",
                    on_click=like_callback,
                    args=(post_id,)
                )
                
                st.markdown("---")
    

def get_friend_posts(user_id):
    """Fetch posts from friends using BigQuery"""
    try:
        # Initialize BigQuery client
        client = bigquery.Client()
        
        # First, get the user's friends from the Friends table
        friends_query = f"""
        SELECT UserId2 as friend_id 
        FROM `section-a6-dream-team.ISE.Friends` 
        WHERE UserId1 = '{user_id}'
        UNION ALL
        SELECT UserId1 as friend_id
        FROM `section-a6-dream-team.ISE.Friends`
        WHERE UserId2 = '{user_id}'
        """
        
        friends_result = client.query(friends_query).result() #Generated by Gemini
        friend_ids = [] 
        
        # Extract friend IDs from the query result 
        for row in friends_result:  
            friend_ids.append(row['friend_id'])
        
        if not friend_ids:
            return []
        
        # Format the list for SQL IN clause - Generated by Gemini
        friend_ids_str = "'" + "','".join(friend_ids) + "'"
        
        # Get posts from friends with user information, ordered by timestamp 
        posts_query = f"""
        SELECT 
            p.PostId, 
            p.AuthorId, 
            p.Timestamp, 
            p.Content, 
            p.ImageUrl,
            u.Name, 
            u.ImageUrl as UserImageUrl,
            u.Username
        FROM `section-a6-dream-team.ISE.Posts` p
        JOIN `section-a6-dream-team.ISE.Users` u 
            ON p.AuthorId = u.UserId
        WHERE p.AuthorId IN ({friend_ids_str})
        ORDER BY p.Timestamp DESC
        LIMIT 10
        """
        
        posts_result = client.query(posts_query).result() #Generated by Gemini
        
        # Convert to list of dictionaries
        posts = []
        for row in posts_result:
            post_dict = dict(row)
            posts.append(post_dict)
            
        return posts
        
    except Exception as e:
        st.subheader(f"can't retrive users posts or cannot display user posts.")
        st.write(f"This is likely due to: {str(e)}")
        # Return empty list as fallback
        return []

def genai_advice(user_profile):
    """Generate a simple piece of fitness advice and encouragement"""
    try:
        # Initialize Vertex AI
        vertexai.init(project="section-a6-dream-team", location="us-central1")
        
        # Create the model
        model = GenerativeModel("gemini-1.0-pro")
        
        # Simple prompt for general fitness advice
        prompt = f"Generate a short, motivational fitness tip. Keep it to 1-2 sentences and make it encouraging."
        
        # Generate the advice
        response = model.generate_content(prompt)
        
        # Return the generated advice
        return response.text.strip()
    
    except Exception as e:
        # Fallback advice in case of API errors
        return f" Remember that every step counts on your fitness journey. Keep going!"