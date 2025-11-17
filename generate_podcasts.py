import json
from datetime import datetime, timedelta

# Sample topics for podcast titles
topics = [
    "Introduction to Resilience", "Overcoming Adversity", "Building Mental Strength", "Stories of Hope",
    "The Power of Community", "Finding Your Purpose", "Healing from Trauma", "Self-Care Strategies",
    "Mindfulness Practices", "Goal Setting Success", "Emotional Intelligence", "Breaking Bad Habits",
    "Positive Thinking", "Managing Stress", "Work-Life Balance", "Relationship Building",
    "Confidence Boost", "Fear Management", "Life Transitions", "Personal Growth",
    "Gratitude Practice", "Sleep and Wellness", "Healthy Boundaries", "Communication Skills",
    "Time Management", "Career Development", "Financial Wellness", "Body Positivity",
    "Spiritual Growth", "Creative Expression", "Dealing with Loss", "Forgiveness Journey",
    "Leadership Skills", "Team Building", "Conflict Resolution", "Active Listening",
    "Empathy Development", "Self-Compassion", "Motivation Mastery", "Productivity Hacks",
    "Focus Techniques", "Memory Improvement", "Learning Strategies", "Critical Thinking",
    "Problem Solving", "Decision Making", "Risk Taking", "Courage Building",
    "Persistence Power", "Adaptability Skills", "Change Management", "Innovation Mindset",
    "Creativity Unleashed", "Art Therapy", "Music Healing", "Nature Connection",
    "Movement Medicine", "Nutrition Basics", "Hydration Importance", "Exercise Benefits",
    "Yoga Practice", "Meditation Guide", "Breathing Techniques", "Energy Management",
    "Burnout Prevention", "Rest and Recovery", "Play and Joy", "Laughter Therapy",
    "Social Connection", "Family Dynamics", "Parenting Tips", "Elder Care",
    "Teen Support", "Child Development", "Education Success", "Learning Disabilities",
    "Special Needs", "Inclusion Matters", "Diversity Celebration", "Cultural Awareness",
    "Global Perspectives", "Environmental Stewardship", "Sustainability Living", "Minimalism",
    "Digital Detox", "Tech Balance", "Online Safety", "Social Media Health",
    "Content Creation", "Public Speaking", "Writing Skills", "Storytelling Art",
    "Performance Anxiety", "Stage Presence", "Authentic Self", "Personal Branding",
    "Networking Tips", "Mentorship Value", "Legacy Building", "Life Reflection"
]

# Sample YouTube video IDs (popular motivational/educational content)
youtube_ids = [
    "dQw4w9WgXcQ", "jNQXAC9IVRw", "9bZkp7q19f0", "kJQP7kiw5Fk", "L_jWHffIx5E",
    "YQHsXMglC9A", "fJ9rUzIMcZQ", "ZXsQAXx_ao0", "60ItHLz5WEA", "hT_nvWreIhg",
    "CevxZvSJLk8", "UF8uR6Z6KLc", "6Dh-RL__uN4", "QH2-TGUlwu4", "nfWlot6h_JM",
    "oHg5SJYRHA0", "OPf0YbXqDm0", "yER2Vn6K-Zk", "ih2xubMaZWI", "Sv6dMFF_yts"
]

podcasts = []
base_date = datetime(2025, 1, 1, 10, 0, 0)

for i in range(100):
    podcast_id = i + 1
    topic_idx = i % len(topics)
    youtube_idx = i % len(youtube_ids)
    
    # Create varied upload dates
    days_offset = i * 3  # Every 3 days
    upload_date = base_date + timedelta(days=days_offset)
    
    # Vary stats based on position (older = more plays typically)
    plays = 50 + (i * 5) + (i % 50)
    likes = int(plays * 0.3) + (i % 20)
    downloads = int(plays * 0.15) + (i % 10)
    
    podcast = {
        "id": podcast_id,
        "title": f"Episode {podcast_id}: {topics[topic_idx]}",
        "description": f"In this episode, we dive deep into {topics[topic_idx].lower()}. Learn practical strategies, hear inspiring stories, and discover tools to strengthen your resilience journey.",
        "type": "youtube",
        "url": f"https://www.youtube.com/embed/{youtube_ids[youtube_idx]}",
        "upload_date": upload_date.isoformat(),
        "likes": likes,
        "downloads": downloads,
        "plays": plays
    }
    podcasts.append(podcast)

# Create notifications for the latest 10 podcasts
notifications = []
for i in range(10):
    idx = 99 - i  # Get last 10 podcasts
    notifications.append({
        "id": i + 1,
        "message": f"New podcast uploaded: {podcasts[idx]['title']}",
        "date": podcasts[idx]['upload_date']
    })

# Full data structure
data = {
    "podcasts": podcasts,
    "host_info": {
        "username": "",
        "password": "",
        "profile_pic": "",
        "about": "Welcome to Dawn's Resilience Podcast - A journey of strength, hope, and transformation. We share stories of overcoming adversity, building mental strength, and finding hope in difficult times. With 100 episodes covering topics from mindfulness to personal growth, there's something for everyone on their resilience journey.",
        "contact": "Email: dawn@resilience.com | Phone: (555) 123-4567 | Follow us on social media @DawnsResilience"
    },
    "settings": {
        "global_wallpaper": "",
        "welcome_message": "🌅 Welcome to Dawn's Resilience - Where stories inspire strength! 💪✨"
    },
    "notifications": notifications
}

# Write to file
with open('data.json', 'w') as f:
    json.dump(data, f, indent=2)

print("✅ Successfully generated 100 podcast episodes!")
print(f"📊 Total podcasts: {len(podcasts)}")
print(f"📅 Date range: {podcasts[0]['upload_date']} to {podcasts[-1]['upload_date']}")
print(f"🔔 Notifications: {len(notifications)}")
