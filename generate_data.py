
import pandas as pd
import numpy as np

np.random.seed(42)

N = 1000

platforms = ["Instagram", "Facebook", "YouTube", "X"]
content_types = ["Image", "Video", "Reel", "Carousel"]

hashtags = [
    "#Technology", "#Lifestyle", "#Education",
    "#Travel", "#Fitness", "#Business",
    "#Marketing", "#Entertainment"
]

platform = np.random.choice(
    platforms, N, p=[0.35, 0.25, 0.20, 0.20]
)

content = np.random.choice(
    content_types, N, p=[0.25, 0.30, 0.30, 0.15]
)

# Platform-based reach multipliers
multipliers = {
    "Instagram": 1.2,
    "Facebook": 0.9,
    "YouTube": 1.8,
    "X": 0.7
}

rows = []

dates = pd.date_range(
    "2025-01-01", "2025-12-31", freq="D"
)

for i in range(N):

    p = platform[i]
    c = content[i]

    followers = {
        "Instagram": 120000,
        "Facebook": 85000,
        "YouTube": 250000,
        "X": 65000
    }[p]

    reach = int(
        np.random.randint(5000, 50000)
        * multipliers[p]
    )

    impressions = int(
        reach * np.random.uniform(1.1, 2.0)
    )

    content_multiplier = {
        "Image": 1.0,
        "Video": 1.3,
        "Reel": 1.5,
        "Carousel": 1.2
    }[c]

    engagement = np.random.uniform(0.04, 0.12)
    engagement *= content_multiplier

    total = int(reach * engagement)

    likes = int(total * np.random.uniform(0.65, 0.80))
    comments = int(total * np.random.uniform(0.10, 0.20))
    shares = max(0, total - likes - comments)

    rows.append({
        "Post_ID": f"P{i+1:04d}",
        "Platform": p,
        "Post_Date": dates[np.random.randint(len(dates))],
        "Post_Hour": np.random.randint(6, 24),
        "Content_Type": c,
        "Likes": likes,
        "Comments": comments,
        "Shares": shares,
        "Impressions": impressions,
        "Reach": reach,
        "Hashtag": np.random.choice(hashtags),
        "Followers": followers
    })

df = pd.DataFrame(rows)

# Add missing values for preprocessing practice
for column in ["Likes", "Comments", "Shares"]:
    indexes = np.random.choice(
        df.index, 10, replace=False
    )
    df.loc[indexes, column] = np.nan

df.to_csv("social_media_data.csv", index=False)

print("Dataset generated successfully!")
print("Total records:", len(df))
print(df.head())
print("\nMissing values:")
print(df.isnull().sum())
