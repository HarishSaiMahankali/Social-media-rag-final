# frontend/streamlit_app.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import asyncio
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.rag_system import SocialMediaRAG
#from app.models.trend_detector import TrendDetector
from data.ingestion.twitter_client import TwitterClient
from data.processing.content_filter import filter_profanity
from data.processing.sentiment_analyzer import analyze_sentiment

st.set_page_config(
    page_title="Social Media RAG & Trend Analysis",
    page_icon="📱",
    layout="wide"
)

# Initialize session state
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = SocialMediaRAG()
#if 'trend_detector' not in st.session_state:
    #st.session_state.trend_detector = TrendDetector()
if 'sample_data_loaded' not in st.session_state:
    st.session_state.sample_data_loaded = False

def load_sample_data():
    """Load sample social media data for demonstration"""
    sample_posts = []

    base_topics = [
        ("#ChatGPT", "AI is changing everything. #AI #Technology"),
        ("#ClimateAction", "Climate change protests happening worldwide today. #Environment"),
        ("#Crypto", "Bitcoin just broke another resistance level. #BTC #Web3"),
        ("#Fitness", "Morning workout done, feeling great! #Health #Gym"),
        ("#Productivity", "Tried a new time-blocking method and focus is 🔥"),
        ("#Startups", "Pitching our MVP to investors this week. #FounderLife"),
        ("#Gaming", "New update dropped and the graphics are insane. #PCGaming"),
        ("#DataScience", "Just shipped a new model to production. #ML #AI"),
        ("#Design", "Dark mode UI is finally live. #UX #UI"),
        ("#RemoteWork", "Coworking from a café today. #DigitalNomad"),
        ("#Education", "Online courses have changed how I learn. #LifelongLearning"),
        ("#Music", "This new album is on repeat all day. #NowPlaying"),
        ("#Movies", "The plot twist in this film… I did NOT see that coming."),
        ("#Travel", "Booked tickets to Japan for spring. #Sakura"),
        ("#Food", "Homemade ramen night was a success. #Foodie"),
        ("#MentalHealth", "Remember to take breaks and drink water. #SelfCare"),
        ("#Football", "Last-minute goal!! What a match. #Sports"),
        ("#Stocks", "Market volatility is wild this week. #Investing"),
        ("#Cloud", "Migrated our monolith to microservices. #DevOps"),
        ("#Android", "New beta build is buttery smooth. #MobileDev"),
        ("#Cybersecurity", "Zero-day patch released today. #InfoSec"),
        ("#Sustainability", "Solar adoption is rising fast. #GreenTech"),
        ("#Healthcare", "Wearables are enabling remote monitoring. #MedTech"),
        ("#Ecommerce", "Flash sale blew through inventory. #RetailTech"),
        ("#Photography", "Sunset timelapse experiment worked! #Creator"),
        ("#Podcasting", "Recorded 3 episodes in one day. #Content"),
        ("#AIethics", "Debating regulation frameworks. #ResponsibleAI"),
        ("#NFT", "Art drop sold out in minutes. #DigitalArt"),
        ("#SmartHome", "Automated lighting scenes for winter. #IoT"),
        ("#SpaceTech", "New satellite launch scheduled tonight."),
        ("#ClimateJustice", "Communities demand equitable policies."),
        ("#AgriTech", "Drones scouting crops for pests. #Farming"),
        ("#EdTech", "Adaptive learning boosted engagement."),
        ("#CleanEnergy", "Hydrogen pilots rolling out. #Energy"),
        ("#FinTech", "Instant payments adoption growing."),
        ("#BioTech", "CRISPR breakthroughs announced."),
        ("#DigitalArt", "Generative art collab released."),
        ("#Mobility", "EV charging network expanded."),
        ("#SmartCity", "Urban sensors tracking air quality."),
        ("#WomenInTech", "Panel on leadership and equity."),
    ]

    # Extend to at least 75 keywords with synthetic topics
    additional_topics = [
        (f"#Trend{i}", f"Community discussion on emerging topic {i}. #Insights")
        for i in range(1, 76 - len(base_topics) + 1)
    ]

    topics = base_topics + additional_topics

    post_id = 1
    now = datetime.now()
    platforms = ['twitter', 'reddit', 'instagram', 'youtube', 'tiktok', 'linkedin']
    sentiment_cycle = ['positive', 'neutral', 'negative', 'positive', 'negative', 'neutral']

    # Generate multiple variations per topic
    for topic, tail in topics:
        for variation in range(3):
            hours_ago = (post_id % 72)  # spread over the last 3 days
            sample_posts.append(
                {
                    "id": post_id,
                    "text": f"Post {post_id}: Talking about {topic}. {tail}",
                    "author": f"user_{(post_id % 25) + 1}",
                    "created_at": now - timedelta(hours=hours_ago, minutes=variation * 11),
                    "retweet_count": 7 * variation + (post_id % 40),
                    "favorite_count": 12 * variation + (post_id % 90),
                    "platform": platforms[(post_id - 1) % len(platforms)],
                    "topic": topic,
                    "sentiment_hint": sentiment_cycle[(post_id - 1) % len(sentiment_cycle)],
                }
            )
            post_id += 1

    # 1) Filter out posts containing blacklisted words
    sample_posts = filter_profanity(sample_posts)

    # 2) Analyze sentiment for each post
    sample_posts = analyze_sentiment(sample_posts)

    # 3) Add cleaned & annotated posts to the RAG system
    st.session_state.rag_system.add_posts(sample_posts)

    return sample_posts


def get_posts_dataframe() -> pd.DataFrame:
    """Convert stored posts into a dataframe for analytics."""
    if not st.session_state.rag_system.posts:
        return pd.DataFrame()

    rows = []
    sentiment_map = {'positive': 1, 'neutral': 0, 'negative': -1}

    for record in st.session_state.rag_system.posts:
        meta = record['metadata'].copy()
        meta['topic'] = meta.get('topic', 'General')
        meta['engagement'] = meta.get('retweet_count', 0) + meta.get('favorite_count', 0)
        meta['sentiment'] = meta.get('sentiment', 'neutral')
        meta['sentiment_score'] = sentiment_map.get(meta['sentiment'], 0)
        rows.append(meta)

    return pd.DataFrame(rows)


def compute_trending_topics(posts_df: pd.DataFrame, top_n: int) -> pd.DataFrame:
    if posts_df.empty:
        return pd.DataFrame()

    agg = (
        posts_df.groupby('topic')
        .agg(
            mentions=('id', 'count'),
            avg_engagement=('engagement', 'mean'),
            sentiment_score=('sentiment_score', 'mean')
        )
        .reset_index()
    )

    agg['sentiment_label'] = agg['sentiment_score'].apply(
        lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
    )

    return agg.sort_values(['mentions', 'avg_engagement'], ascending=False).head(top_n)


def compute_engagement_timeline(posts_df: pd.DataFrame) -> pd.DataFrame:
    if posts_df.empty:
        return pd.DataFrame()

    df = posts_df.copy()
    df['created_at'] = pd.to_datetime(df['created_at'])
    timeline = (
        df.resample('6H', on='created_at')
        .agg(total_engagement=('engagement', 'sum'))
        .reset_index()
    )
    return timeline


def main():
    st.title("🌐 Social Media RAG with Trend Analysis")
    st.markdown("Analyze trending topics and get contextual insights from social media content")
    
    # Sidebar
    st.sidebar.header("Configuration")
    
    # API Keys section
    with st.sidebar.expander("API Configuration"):
        openai_key = st.text_input("OpenAI API Key", type="password")
        twitter_keys = {
            'api_key': st.text_input("Twitter API Key", type="password"),
            'api_secret': st.text_input("Twitter API Secret", type="password"),
            'access_token': st.text_input("Twitter Access Token", type="password"),
            'access_token_secret': st.text_input("Twitter Access Token Secret", type="password")
        }
    
    keyword_limit = st.sidebar.slider(
        "Number of keywords to analyze", min_value=5, max_value=75, value=15, step=5
    )
    extra_keywords_raw = st.sidebar.text_input(
        "Additional keywords to highlight (comma separated)", ""
    )
    extra_keywords = [kw.strip() for kw in extra_keywords_raw.split(",") if kw.strip()]
    
    # Load sample data
    if st.sidebar.button("Load Sample Data"):
        sample_posts = load_sample_data()
        st.session_state.sample_data_loaded = True
        st.sidebar.success(f"Loaded {len(sample_posts)} sample posts")

    posts_df = get_posts_dataframe() if st.session_state.sample_data_loaded else pd.DataFrame()
    
    # Main content
    tab1, tab2, tab3, tab4 = st.tabs(["🔥 Trending Topics", "🤖 RAG Query", "📊 Analytics", "⚙️ Data Collection"])
    
    with tab1:
        st.header("Trending Topics Dashboard")
        
        if st.session_state.sample_data_loaded and not posts_df.empty:
            filtered_posts = posts_df.copy()
            if extra_keywords:
                filtered_posts = filtered_posts[
                    filtered_posts['topic'].isin(extra_keywords)
                ]
                if filtered_posts.empty:
                    st.warning("No posts match the provided keywords; showing overall trends.")
                    filtered_posts = posts_df

            trending_df = compute_trending_topics(filtered_posts, keyword_limit)
            if trending_df.empty:
                st.info("Need more data to compute trends. Load sample data again.")
            else:
                col1, col2 = st.columns([2, 1])

                with col1:
                    fig = px.bar(
                        trending_df,
                        x='topic',
                        y='mentions',
                        title=f"Top {len(trending_df)} Keywords by Mentions",
                        color='sentiment_label',
                        color_discrete_map={'positive': 'green', 'neutral': 'blue', 'negative': 'red'}
                    )
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    st.subheader("Top Trends")
                    for _, trend in trending_df.iterrows():
                        st.metric(
                            trend['topic'],
                            f"{trend['mentions']} mentions",
                            f"{trend['avg_engagement']:.1f} avg engagement"
                        )

                st.dataframe(
                    trending_df.rename(columns={
                        'topic': 'Keyword',
                        'mentions': 'Mentions',
                        'avg_engagement': 'Avg Engagement',
                        'sentiment_label': 'Sentiment'
                    })[['Keyword', 'Mentions', 'Avg Engagement', 'Sentiment']],
                    hide_index=True,
                    use_container_width=True
                )
        else:
            st.info("Please load sample data from the sidebar to see trending topics.")
    
    with tab2:
        st.header("RAG-based Query Interface")
        
        if st.session_state.sample_data_loaded:
            query = st.text_input("Enter your query about social media trends:")
            
            if st.button("Analyze Query") and query:
                with st.spinner("Analyzing social media content..."):
                    result = st.session_state.rag_system.analyze_query(query)
                
                st.subheader("Generated Response")
                st.write(result['generated_response'])
                
                st.subheader("Relevant Posts")
                relevant_posts = result['relevant_posts']

                if relevant_posts:
                    table_rows = []
                    for i, post in enumerate(relevant_posts, start=1):
                        metadata = post['metadata']
                        engagement = metadata.get('retweet_count', 0) + metadata.get('favorite_count', 0)
                        text = metadata.get('text', '')
                        preview = text if len(text) <= 140 else f"{text[:137]}..."

                        table_rows.append({
                            "Rank": i,
                            "Similarity": round(post['similarity_score'], 2),
                            "Platform": metadata.get('platform', 'unknown').title(),
                            "Author": metadata.get('author', 'unknown'),
                            "Sentiment": metadata.get('sentiment', 'unknown'),
                            "Engagement": engagement,
                            "Content Preview": preview
                        })

                    df_posts = pd.DataFrame(table_rows)
                    st.dataframe(df_posts, hide_index=True, use_container_width=True)

                    with st.expander("View detailed retrieved posts"):
                        for i, post in enumerate(relevant_posts, start=1):
                            st.markdown(f"**Post {i} (Similarity: {post['similarity_score']:.2f})**")
                            st.text(post['document'])
                            st.json(post['metadata'])
                else:
                    st.info("No matching posts were found for this query.")
        else:
            st.info("Please load sample data from the sidebar to use the RAG system.")
    
    with tab3:
        st.header("Analytics Dashboard")
        
        if st.session_state.sample_data_loaded and not posts_df.empty:
            col1, col2 = st.columns(2)

            with col1:
                platform_counts = posts_df.groupby('platform').agg(
                    total_engagement=('engagement', 'sum')
                ).reset_index()
                fig = px.pie(
                    platform_counts,
                    values='total_engagement',
                    names='platform',
                    title="Engagement Distribution by Platform"
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                timeline_df = compute_engagement_timeline(posts_df)
                if timeline_df.empty:
                    st.info("Not enough timestamp data for timeline yet.")
                else:
                    fig = px.line(
                        timeline_df,
                        x='created_at',
                        y='total_engagement',
                        title='6-hour Engagement Timeline'
                    )
                    st.plotly_chart(fig, use_container_width=True)

            st.subheader("Sentiment Breakdown")
            sentiment_counts = posts_df.groupby('sentiment').size().reset_index(name='count')
            st.bar_chart(sentiment_counts.set_index('sentiment'))
        else:
            st.info("Load sample data to view analytics.")
    
    with tab4:
        st.header("Data Collection")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Collection Settings")
            keywords = st.text_area("Keywords to track (one per line)", 
                                   value="AI\nClimate Change\nTechnology")
            max_posts = st.slider("Max posts per keyword", 10, 500, 100)
        
        with col2:
            st.subheader("Collection Status")
            st.info("Real-time collection requires valid API keys")
            
            if st.button("Start Collection"):
                if all(twitter_keys.values()):
                    st.success("Collection started! (This is a demo)")
                else:
                    st.error("Please provide Twitter API keys")

if __name__ == "__main__":
    main()