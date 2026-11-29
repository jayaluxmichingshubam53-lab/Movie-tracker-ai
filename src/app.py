 
import streamlit as st
import pandas as pd
import json
from pathlib import Path
 
# -----------------------------
# PATHS
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "movies.csv"
WATCHLIST_FILE = BASE_DIR / "data" / "watchlist.json"
 
# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Movie Tracker AI",
    page_icon="🎬",
    layout="wide"
)
 
st.title("🎬 Movie Tracker AI")
st.write("Discover movies, get recommendations, and manage your personal watchlist!")
 
# -----------------------------
# LOAD MOVIE DATA
# -----------------------------
@st.cache_data
def load_movies():
    return pd.read_csv(DATA_FILE)
 
movies = load_movies()
 
# -----------------------------
# WATCHLIST STORAGE
# -----------------------------
def load_watchlist():
    if WATCHLIST_FILE.exists():
        try:
            with open(WATCHLIST_FILE, "r") as file:
                return json.load(file)
        except:
            return {}
    return {}
 
def save_watchlist():
    WATCHLIST_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(WATCHLIST_FILE, "w") as file:
        json.dump(st.session_state.watchlist, file, indent=4)
 
if "watchlist" not in st.session_state:
    st.session_state.watchlist = load_watchlist()
 
# -----------------------------
# SIDEBAR
# -----------------------------
st.sidebar.title("🎬 Movie Tracker")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Search Movies", "Browse Movies",
     "Recommendations", "My Watchlist"]
)
 
# -----------------------------
# DASHBOARD
# -----------------------------
if page == "Dashboard":
 
    st.header("📊 Dashboard")
 
    total_movies = len(movies)
    total_watchlist = len(st.session_state.watchlist)
 
    watched_count = sum(
        1 for item in st.session_state.watchlist.values()
        if item.get("watched", False)
    )
 
    unwatched_count = total_watchlist - watched_count
 
    ratings = [
        item.get("rating")
        for item in st.session_state.watchlist.values()
        if item.get("rating") is not None
    ]
 
    average_rating = (
        sum(ratings) / len(ratings) if ratings else 0
    )
 
    col1, col2, col3, col4 = st.columns(4)
 
    col1.metric("🎞️ Total Movies", total_movies)
    col2.metric("❤️ Watchlist", total_watchlist)
    col3.metric("✅ Watched", watched_count)
    col4.metric("⭐ Average Rating", f"{average_rating:.1f}/5")
 
    st.subheader("🍿 Your Movie Collection")
 
    st.write(f"Movies you still want to watch: **{unwatched_count}**")
    st.write(f"Movies you have watched: **{watched_count}**")
 
    if total_watchlist > 0:
        progress = watched_count / total_watchlist
        st.progress(progress)
        st.caption("Watchlist completion progress")
 
    st.subheader("🔥 Top Rated Movies")
 
    top_movies = movies.sort_values(
        by="rating", ascending=False
    ).head(5)
 
    st.dataframe(
        top_movies[["title", "genre", "year", "rating"]],
        use_container_width=True
    )
 
# -----------------------------
# SEARCH MOVIES
# -----------------------------
elif page == "Search Movies":
 
    st.header("🔍 Search Movies")
 
    search_term = st.text_input(
        "Enter a movie title"
    )
 
    if search_term:
        results = movies[
            movies["title"].str.contains(
                search_term, case=False, na=False
            )
        ]
 
        if not results.empty:
            st.success(f"Found {len(results)} movie(s)")
 
            st.dataframe(
                results[["title", "genre", "year", "rating"]],
                use_container_width=True
            )
        else:
            st.warning("No movies found.")
 
# -----------------------------
# BROWSE MOVIES
# -----------------------------
elif page == "Browse Movies":
 
    st.header("🎞️ Browse Movies")
 
    genres = ["All"] + sorted(
        movies["genre"].dropna().unique().tolist()
    )
 
    selected_genre = st.selectbox(
        "Filter by Genre",
        genres
    )
 
    if selected_genre == "All":
        filtered_movies = movies
    else:
        filtered_movies = movies[
            movies["genre"] == selected_genre
        ]
 
    st.write(f"Showing **{len(filtered_movies)} movies**")
 
    st.dataframe(
        filtered_movies[["title", "genre", "year", "rating"]],
        use_container_width=True
    )
 
# -----------------------------
# RECOMMENDATIONS
# -----------------------------
elif page == "Recommendations":
 
    st.header("🤖 Movie Recommendations")
 
    movie_titles = movies["title"].tolist()
 
    selected_movie = st.selectbox(
        "Choose a movie you like",
        movie_titles
    )
 
    selected_movie_data = movies[
        movies["title"] == selected_movie
    ].iloc[0]
 
    selected_genre = selected_movie_data["genre"]
 
    st.write(f"Genre: **{selected_genre}**")
 
    recommendations = movies[
        (movies["genre"] == selected_genre) &
        (movies["title"] != selected_movie)
    ]
 
    if not recommendations.empty:
 
        st.subheader("🍿 Movies you may like")
 
        st.dataframe(
            recommendations[["title", "genre", "year", "rating"]],
            use_container_width=True
        )
 
    else:
        st.info("No recommendations available for this genre.")
 
# -----------------------------
# WATCHLIST
# -----------------------------
elif page == "My Watchlist":
 
    st.header("❤️ My Watchlist")
 
    movie_titles = movies["title"].tolist()
 
    selected_watchlist_movie = st.selectbox(
        "Choose a movie to add",
        movie_titles,
        key="add_watchlist_movie"
    )
 
    if st.button("➕ Add to Watchlist"):
 
        if selected_watchlist_movie not in st.session_state.watchlist:
 
            st.session_state.watchlist[
                selected_watchlist_movie
            ] = {
                "watched": False,
                "rating": None
            }
 
            save_watchlist()
 
            st.success(
                f"{selected_watchlist_movie} added to your Watchlist!"
            )
 
            st.rerun()
 
        else:
            st.warning("This movie is already in your Watchlist.")
 
    st.divider()
 
    if st.session_state.watchlist:
 
        st.subheader("🎬 Movies I Want to Watch")
 
        for movie in list(st.session_state.watchlist.keys()):
 
            movie_data = st.session_state.watchlist[movie]
 
            col1, col2, col3, col4 = st.columns([3, 1, 2, 1])
 
            with col1:
                st.write(f"🎥 **{movie}**")
 
            with col2:
                watched = st.checkbox(
                    "Watched",
                    value=movie_data.get("watched", False),
                    key=f"watched_{movie}"
                )
 
                st.session_state.watchlist[movie]["watched"] = watched
 
            with col3:
 
                rating_options = [
                    "Not rated", "1", "2", "3", "4", "5"
                ]
 
                current_rating = movie_data.get("rating")
 
                default_rating = (
                    str(current_rating)
                    if current_rating is not None
                    else "Not rated"
                )
 
                rating = st.selectbox(
                    "⭐ My Rating",
                    rating_options,
                    index=rating_options.index(default_rating),
                    key=f"rating_{movie}"
                )
 
                if rating == "Not rated":
                    st.session_state.watchlist[movie]["rating"] = None
                else:
                    st.session_state.watchlist[movie]["rating"] = int(rating)
 
            with col4:
 
                if st.button(
                    "❌ Remove",
                    key=f"remove_{movie}"
                ):
 
                    del st.session_state.watchlist[movie]
 
                    save_watchlist()
 
                    st.rerun()
 
        save_watchlist()
 
    else:
 
        st.info(
            "Your Watchlist is empty. Add movies you want to watch!"
        )
 
# -----------------------------
# FOOTER
# -----------------------------
st.divider()
 
st.caption(
    "🎬 Movie Tracker AI | Built with Streamlit and Python"
)
 