
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio

# Match Plotly chart interiors to the dark dashboard theme
pio.templates.default = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#8B5CF6", "#38BDF8", "#EC4899", "#22C55E",
    "#F59E0B", "#A78BFA", "#14B8A6", "#F472B6"
]

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Social Media Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. PROFESSIONAL DESIGN
# ==========================================

with open("style_dark.css", "r", encoding="utf-8") as css_file:
    st.markdown(
        f"<style>{css_file.read()}</style>",
        unsafe_allow_html=True
    )

# ==========================================
# 3. TITLE
# ==========================================

st.title("📊 Social Media Engagement Analysis")

st.markdown(
    "Analyze platform performance, content engagement "
    "and audience interaction."
)

st.caption(
    "Interactive Analytics Dashboard | Synthetic Sample Data"
)

# ==========================================
# 4. LOAD DATA
# ==========================================

@st.cache_data
def load_data(file):
    return pd.read_csv(file)

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV Dataset",
    type=["csv"]
)

if uploaded_file is not None:
    raw_df = load_data(uploaded_file)
else:
    try:
        raw_df = load_data("social_media_data.csv")
    except FileNotFoundError:
        st.error(
            "Dataset not found. Please run generate_data.py first."
        )
        st.stop()

# ==========================================
# 5. DATA PREPROCESSING
# ==========================================

df = raw_df.copy()

required_columns = [
    "Post_ID", "Platform", "Post_Date",
    "Content_Type", "Likes", "Comments",
    "Shares", "Impressions", "Reach",
    "Hashtag", "Followers"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

original_count = len(df)

df = df.drop_duplicates()

df["Post_Date"] = pd.to_datetime(
    df["Post_Date"], errors="coerce"
)

df = df.dropna(subset=["Post_Date"])

numeric_columns = [
    "Likes", "Comments", "Shares",
    "Impressions", "Reach", "Followers"
]

for col in numeric_columns:

    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

    median_value = df[col].median()

    if pd.isna(median_value):
        median_value = 0

    df[col] = df[col].fillna(median_value)
    df[col] = df[col].clip(lower=0)

# Date features

df["Day"] = df["Post_Date"].dt.day_name()
df["Month"] = df["Post_Date"].dt.strftime("%b")
df["Month_Number"] = df["Post_Date"].dt.month

if "Post_Hour" not in df.columns:
    df["Post_Hour"] = 12

df["Post_Hour"] = pd.to_numeric(
    df["Post_Hour"], errors="coerce"
).fillna(12).clip(0, 23)

# Engagement calculations

df["Total_Engagement"] = (
    df["Likes"] +
    df["Comments"] +
    df["Shares"]
)

df["Engagement_Rate"] = np.where(
    df["Reach"] > 0,
    df["Total_Engagement"] /
    df["Reach"] * 100,
    0
)

# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Filters")

platform_options = sorted(
    df["Platform"].dropna().unique()
)

selected_platforms = st.sidebar.multiselect(
    "Select Platform",
    platform_options,
    default=platform_options
)

content_options = sorted(
    df["Content_Type"].dropna().unique()
)

selected_content = st.sidebar.multiselect(
    "Select Content Type",
    content_options,
    default=content_options
)

min_date = df["Post_Date"].min().date()
max_date = df["Post_Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = date_range[0]
    end_date = date_range[0]

filtered_df = df[
    df["Platform"].isin(selected_platforms) &
    df["Content_Type"].isin(selected_content) &
    (df["Post_Date"].dt.date >= start_date) &
    (df["Post_Date"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# ==========================================
# 7. DATA PREPROCESSING SUMMARY
# ==========================================

with st.expander("View data preprocessing summary"):

    c1, c2, c3 = st.columns(3)

    c1.metric("Original Records", original_count)
    c2.metric("Cleaned Records", len(df))
    c3.metric(
        "Duplicates Removed",
        original_count - len(raw_df.drop_duplicates())
    )

    st.write("Cleaned Dataset")
    st.dataframe(
        df.head(20),
        use_container_width=True
    )

    st.write("Missing Values")
    st.dataframe(
        df.isnull().sum().rename("Missing Values")
    )

# ==========================================
# 8. KPI DASHBOARD
# ==========================================

st.header("📌 Overall Performance")

total_posts = len(filtered_df)
total_likes = filtered_df["Likes"].sum()
total_comments = filtered_df["Comments"].sum()
total_shares = filtered_df["Shares"].sum()

total_engagement = filtered_df[
    "Total_Engagement"
].sum()

total_reach = filtered_df["Reach"].sum()

engagement_rate = (
    total_engagement / total_reach * 100
    if total_reach > 0 else 0
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Posts", f"{total_posts:,}")
c2.metric("Total Likes", f"{total_likes:,.0f}")
c3.metric("Total Comments", f"{total_comments:,.0f}")

c4, c5, c6 = st.columns(3)

c4.metric("Total Shares", f"{total_shares:,.0f}")
c5.metric("Total Engagement", f"{total_engagement:,.0f}")
c6.metric("Engagement Rate", f"{engagement_rate:.2f}%")

st.divider()

# ==========================================
# 9. PLATFORM ANALYSIS
# ==========================================

st.header("🌐 Platform Performance Analysis")

platform_data = (
    filtered_df.groupby("Platform")
    .agg(
        Engagement=("Total_Engagement", "sum"),
        Reach=("Reach", "sum"),
        Posts=("Post_ID", "count")
    )
    .reset_index()
)

platform_data["Engagement_Rate"] = np.where(
    platform_data["Reach"] > 0,
    platform_data["Engagement"] /
    platform_data["Reach"] * 100,
    0
)

c1, c2 = st.columns(2)

with c1:

    fig = px.bar(
        platform_data,
        x="Platform",
        y="Engagement",
        color="Platform",
        title="Total Engagement by Platform",
        text_auto=".2s"
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

with c2:

    fig = px.bar(
        platform_data,
        x="Platform",
        y="Engagement_Rate",
        color="Platform",
        title="Engagement Rate by Platform",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

# ==========================================
# 10. CONTENT ANALYSIS
# ==========================================

st.header("🎬 Content Performance Analysis")

content_data = (
    filtered_df.groupby("Content_Type")
    .agg(
        Engagement=("Total_Engagement", "sum"),
        Average_Rate=("Engagement_Rate", "mean"),
        Posts=("Post_ID", "count")
    )
    .reset_index()
)

c1, c2 = st.columns(2)

with c1:

    fig = px.pie(
        content_data,
        names="Content_Type",
        values="Engagement",
        hole=0.45,
        title="Engagement by Content Type"
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

with c2:

    fig = px.bar(
        content_data,
        x="Content_Type",
        y="Average_Rate",
        color="Content_Type",
        title="Average Engagement Rate",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

# ==========================================
# 11. MONTHLY TREND
# ==========================================

st.header("📈 Monthly Engagement Trends")

trend_data = (
    filtered_df.groupby("Month_Number")
    .agg(
        Engagement=("Total_Engagement", "sum")
    )
    .reset_index()
)

trend_data["Month"] = pd.to_datetime(
    trend_data["Month_Number"],
    format="%m"
).dt.strftime("%b")

fig = px.line(
    trend_data,
    x="Month",
    y="Engagement",
    markers=True,
    title="Monthly Engagement Trend"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 12. DAY-WISE ANALYSIS
# ==========================================

st.header("📅 Day-wise Engagement Analysis")

day_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

day_data = (
    filtered_df.groupby("Day")
    .agg(
        Average_Engagement=("Total_Engagement", "mean"),
        Posts=("Post_ID", "count")
    )
    .reindex(day_order)
    .reset_index()
)

fig = px.bar(
    day_data,
    x="Day",
    y="Average_Engagement",
    color="Average_Engagement",
    title="Average Engagement by Day"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 13. POSTING HOUR ANALYSIS
# ==========================================

st.header("⏰ Posting Time Analysis")

hour_data = (
    filtered_df.groupby("Post_Hour")
    .agg(
        Average_Engagement=("Total_Engagement", "mean")
    )
    .reset_index()
)

fig = px.line(
    hour_data,
    x="Post_Hour",
    y="Average_Engagement",
    markers=True,
    title="Average Engagement by Posting Hour"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 14. HASHTAG ANALYSIS
# ==========================================

st.header("#️⃣ Hashtag Performance")

hashtag_data = (
    filtered_df.groupby("Hashtag")
    .agg(
        Engagement=("Total_Engagement", "sum"),
        Posts=("Post_ID", "count")
    )
    .reset_index()
    .sort_values("Engagement", ascending=False)
)

fig = px.bar(
    hashtag_data,
    x="Hashtag",
    y="Engagement",
    color="Engagement",
    title="Engagement by Hashtag"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 15. CORRELATION ANALYSIS
# ==========================================

st.header("🔍 Correlation Analysis")

corr = filtered_df[
    ["Likes", "Comments", "Shares",
     "Reach", "Impressions"]
].corr()

fig = px.imshow(
    corr,
    text_auto=".2f",
    color_continuous_scale="Blues",
    title="Correlation Between Engagement Metrics"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 16. REACH VS ENGAGEMENT
# ==========================================

st.header("🎯 Reach vs Engagement")

fig = px.scatter(
    filtered_df,
    x="Reach",
    y="Total_Engagement",
    color="Platform",
    size="Likes",
    hover_data=["Post_ID", "Content_Type"],
    title="Reach vs Total Engagement"
)

st.plotly_chart(
    fig, use_container_width=True
)

# ==========================================
# 17. TOP 10 POSTS
# ==========================================

st.header("🏆 Top 10 Performing Posts")

top_posts = filtered_df.nlargest(
    10, "Total_Engagement"
)

st.dataframe(
    top_posts[
        [
            "Post_ID", "Platform", "Content_Type",
            "Likes", "Comments", "Shares",
            "Reach", "Total_Engagement",
            "Engagement_Rate"
        ]
    ],
    use_container_width=True
)

# ==========================================
# 18. DATA STORYTELLING
# ==========================================

st.header("💡 Business Insights & Recommendations")

best_platform = platform_data.loc[
    platform_data["Engagement_Rate"].idxmax(),
    "Platform"
]

best_content = content_data.loc[
    content_data["Average_Rate"].idxmax(),
    "Content_Type"
]

best_day = day_data.loc[
    day_data["Average_Engagement"].idxmax(),
    "Day"
]

best_hour = hour_data.loc[
    hour_data["Average_Engagement"].idxmax(),
    "Post_Hour"
]

st.success(
    f"🏆 Best platform by aggregate engagement rate: "
    f"{best_platform}"
)

st.info(
    f"🎬 Best content type by average engagement rate: "
    f"{best_content}"
)

st.warning(
    f"📅 Highest average engagement day: {best_day}"
)

st.write(
    f"⏰ Highest average engagement posting hour: "
    f"{int(best_hour)}:00"
)

st.subheader("Strategic Recommendations")

st.markdown("""
1. Prioritize platforms with stronger engagement rates.
2. Experiment with high-performing content formats.
3. Test posting schedules around high-performing days.
4. Investigate posts with high reach but low engagement.
5. Monitor comments and shares, not only likes.
6. Evaluate hashtag performance over time.
""")

st.caption(
    "All findings are calculated from the selected data. "
    "The supplied dataset is synthetic and is for demonstration."
)

# ==========================================
# 19. DOWNLOAD DATA
# ==========================================

st.divider()

st.header("📥 Download Cleaned Dataset")

csv = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download CSV Dataset",
    data=csv,
    file_name="cleaned_social_media_data.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")
