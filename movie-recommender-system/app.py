import pickle
import streamlit as st
import pandas as pd
import requests
import time

API_KEY = "e337ee25dd65fb909f6b32be120db5fd"

# Robust poster fetch with fallback
def fetch_poster(movie_id, movie_title=None):
    try:
        # Primary call by movie_id
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path

        # Fallback: search by title if poster_path missing
        if movie_title:
            search_url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
            search_response = requests.get(search_url, timeout=10)
            search_response.raise_for_status()
            search_data = search_response.json()
            if search_data['results']:
                poster_path = search_data['results'][0].get('poster_path')
                if poster_path:
                    return "https://image.tmdb.org/t/p/w500/" + poster_path

        # Final fallback: fixed cinematic poster
        return "https://via.placeholder.com/500x750/000000/FFFFFF?text=CINEMATIC+POSTER"

    except Exception as e:
        print("Error fetching poster:", e)
        # Fixed cinematic poster on error
        return "https://via.placeholder.com/500x750/000000/FFFFFF?text=CINEMATIC+POSTER"

# Recommendation function
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_posters = []

    for i in movies_list:
        movie_id = str(movies.iloc[i[0]].movie_id)
        movie_title = movies.iloc[i[0]].title
        recommended_movies.append(movie_title)
        time.sleep(0.2)
        recommended_movies_posters.append(fetch_poster(movie_id, movie_title))

    return recommended_movies, recommended_movies_posters

# Load Data
movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))

# Custom CSS for Attractive Design
st.markdown("""
    <style>
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1507525428034-b723cf961d3e");
        background-size: cover;
        background-attachment: fixed;
    }
    h1 {
        color: #FFFFFF;
        text-align: center;
        font-family: 'Trebuchet MS', sans-serif;
        text-shadow: 2px 2px 4px #000000;
    }
    div[data-baseweb="select"] {
        background-color: #222;
        color: white;
        border-radius: 8px;
        padding: 5px;
    }
    button[kind="primary"] {
        background-color: #FF6F61;
        color: white;
        border-radius: 8px;
        font-weight: bold;
    }
    p.movie-title {
        text-align: center;
        color: #FFFFFF;
        font-weight: bold;
        text-shadow: 2px 2px 4px #000000;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("<h1>🎬 Movie Recommender System</h1>", unsafe_allow_html=True)

# Dropdown
selected_movie_name = st.selectbox("Select a Movie", movies['title'].values)

# Recommend Button + Card Layout
if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)
    cols = st.columns(5)
    for idx, col in enumerate(cols):
        with col:
            st.image(posters[idx], width=220)
            st.markdown(f"<p class='movie-title'>{names[idx]}</p>", unsafe_allow_html=True)
