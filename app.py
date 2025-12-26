import streamlit as st
import pandas as pd
from transformers import pipeline
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# 1. PAGE CONFIG: Sets the title of the browser tab
st.set_page_config(page_title="2023 Brand Monitor", layout="wide")

# 2. LOAD AI MODEL: We use DistilBERT as requested (it's fast and accurate)
@st.cache_resource # This prevents the app from reloading the model every time you click a button
def load_analysis_tool():
    return pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

sentiment_ai = load_analysis_tool()

# 3. SIDEBAR NAVIGATION
st.sidebar.header("Control Panel")
page = st.sidebar.selectbox("Select a Section", ["Products & Testimonials", "Reviews Analysis"])

# 4. LOAD DATA
df = pd.read_csv("reviews.csv")
df['date'] = pd.to_datetime(df['date'])

# SECTION 1: PRODUCTS & TESTIMONIALS
if page == "Products & Testimonials":
    st.title("📦 Raw Data View")
    st.write("Below is the data scraped from the sandbox environment.")
    st.dataframe(df, use_container_width=True)

# SECTION 2: REVIEWS ANALYSIS (The Core Feature)
else:
    st.title("📊 2023 Sentiment Analysis")
    
    # Month Slider (Mandatory Requirement)
    month_num = st.select_slider(
        "Slide to filter by Month in 2023:",
        options=range(1, 13),
        format_func=lambda x: pd.to_datetime(f'2023-{x}-01').strftime('%B')
    )
    
    # Filter data based on slider
    filtered_df = df[df['date'].dt.month == month_num].copy()
    
    if not filtered_df.empty:
        # Run Sentiment Analysis
        # We take the 'review' column and feed it to the AI
        results = sentiment_ai(filtered_df['review'].tolist())
        
        filtered_df['sentiment'] = [res['label'] for res in results]
        filtered_df['confidence'] = [res['score'] for res in results]
        
        # VISUALIZATION: Bar Chart
        st.subheader(f"Sentiment Results for {pd.to_datetime(f'2023-{month_num}-01').strftime('%B')}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            sentiment_counts = filtered_df['sentiment'].value_counts()
            st.bar_chart(sentiment_counts)
            avg_conf = filtered_df['confidence'].mean()
            st.metric("Avg. Model Confidence", f"{avg_conf:.2%}")

        with col2:
            # BONUS: Word Cloud
            st.write("Common Keywords:")
            text = " ".join(filtered_df['review'])
            wc = WordCloud(background_color="white", width=400, height=200).generate(text)
            fig, ax = plt.subplots()
            ax.imshow(wc, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig)

        # Show the actual reviews
        st.write("### Detailed Review List")
        st.table(filtered_df[['review', 'sentiment', 'confidence']])
    else:
        st.warning("No data found for this month.")