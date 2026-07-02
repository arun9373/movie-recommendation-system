import os
import pickle
import requests
import streamlit as st

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# -----------------------------
# Base Directory
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

movies_path = os.path.join(BASE_DIR, "movies.pkl")
similarity_path = os.path.join(BASE_DIR, "similarity.pkl")

# -----------------------------
# Check Files
# -----------------------------
if not os.path.exists(movies_path):
    st.error("❌ movies.pkl not found!")
    st.stop()

if not os.path.exists(similarity_path):
    st.error("❌ similarity.pkl not found!")
    st.stop()

# -----------------------------
# Load Data
# -----------------------------
with open(movies_path, "rb") as f:
    movies = pickle.load(f)

with open(similarity_path, "rb") as f:
    similarity = pickle.load(f)

# -----------------------------
# TMDB API Key
# -----------------------------
API_KEY = "1c8c81c794ebcde67c91fd49cb157f3d"

# -----------------------------
# Fetch Poster
# -----------------------------
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"

        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return "https://placehold.co/300x450?text=No+Poster"

        data = response.json()

        if data.get("poster_path"):
            return "https://image.tmdb.org/t/p/w500" + data["poster_path"]

        return "https://placehold.co/300x450?text=No+Poster"

    except requests.exceptions.RequestException:
        return "https://placehold.co/300x450?text=No+Internet"

# -----------------------------
# Recommendation Function
# -----------------------------
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movie_list:
        recommended_movies.append(movies.iloc[i[0]].title)

        poster_path = movies.iloc[i[0]].poster_path

        if pd.notna(poster_path):
            poster = "https://image.tmdb.org/t/p/w500" + poster_path
        else:
            poster = "https://placehold.co/300x450?text=No+Poster"

        recommended_posters.append(poster)

    return recommended_movies, recommended_posters

# -----------------------------
# UI
# -----------------------------
st.title("🎬 Movie Recommendation System")

selected_movie = st.selectbox(
    "Select a Movie",
    movies["title"].values
)

if st.button("Recommend 🎥"):

    names, posters = recommend(selected_movie)

    cols = st.columns(5)

    for col, name, poster in zip(cols, names, posters):
        with col:
            st.image(poster, use_container_width=True)
            st.markdown(
                f"<h5 style='text-align:center'>{name}</h5>",
                unsafe_allow_html=True
            )