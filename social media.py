from googleapiclient.discovery import build
import pandas as pd

# -----------------------------------------
# INSERT YOUR KEY HERE
API_KEY = "AIzaSyDkFhE3FBumQAOFsrNskechbqVuTM2QqDc"
CHANNEL_ID = "UC90mQUlz6nQscHDE-Qoy-Xw"
# -----------------------------------------

youtube = build('youtube', 'v3', developerKey=API_KEY)

# Fetch upload playlist ID
channel_response = youtube.channels().list(
    part="contentDetails",
    id=CHANNEL_ID
).execute()

playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

# Fetch all video IDs
videos = []
next_page = None

while True:
    playlist_response = youtube.playlistItems().list(
        part="contentDetails",
        playlistId=playlist_id,
        maxResults=50,
        pageToken=next_page
    ).execute()

    for item in playlist_response['items']:
        videos.append(item['contentDetails']['videoId'])

    next_page = playlist_response.get('nextPageToken')

    if not next_page:
        break

# Fetch Analytics
data = []

for video_id in videos:
    stats = youtube.videos().list(
        part="snippet,statistics",
        id=video_id
    ).execute()

    for item in stats['items']:
        snippet = item['snippet']
        stats = item['statistics']

        data.append({
            "Video_ID": video_id,
            "Title": snippet['title'],
            "Publish_Date": snippet['publishedAt'],
            "Views": stats.get('viewCount', 0),
            "Likes": stats.get('likeCount', 0),
            "Comments": stats.get('commentCount', 0)
        })

df = pd.DataFrame(data)
df.to_csv("youtube_data.csv", index=False)

print("✅ Data downloaded and saved as youtube_data.csv")
