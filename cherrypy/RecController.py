import cherrypy
import json
import random
import numpy as np


class RecController:
    exposed = True

    def __init__(self, db):
        self.db = db
        self.alpha = 0.1  # Learning rate
        self.gamma = 0.9  # Discount factor
        self.epsilon = 0.2  # Exploration-exploitation tradeoff
        self.q_table = {}  # Q-values for user-movie pairs
        self.disliked_movies = {}  # Store movies that users dislike
        self.user_genre_preferences = {}  # Store user genre preferences
        
    @cherrypy.expose
    @cherrypy.tools.json_out()
    def OPTIONS(self, *args, **kwargs):
        cherrypy.response.headers["Access-Control-Allow-Origin"] = "*"
        cherrypy.response.headers["Access-Control-Allow-Methods"] = "GET, PUT, POST, DELETE, OPTIONS"
        cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
        cherrypy.response.status = 200
        return ""

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def DELETE(self):
        """Handles DELETE requests to remove all recommendations."""
        self.db.recommendations.clear()
        return {"result": "success", "message": "All recommendations deleted"}

    def _get_q_value(self, user_id, movie_id):
        return self.q_table.get((user_id, movie_id), 0)

    def _update_q_value(self, user_id, movie_id, reward):
        old_value = self._get_q_value(user_id, movie_id)
        future_rewards = [
            self._get_q_value(user_id, m) for m in self.db.movies if m not in self.disliked_movies.get(user_id, set())
        ]
        max_future_reward = max(future_rewards, default=0)
        new_value = (1 - self.alpha) * old_value + self.alpha * (reward + self.gamma * max_future_reward)
        self.q_table[(user_id, movie_id)] = new_value

    def _update_user_genre_preferences(self, user_id, movie_id, rating):
        """Updates the user’s genre preferences based on ratings."""
        genres = self.db.movies.get(str(movie_id), {}).get("genres", "").split('|')

        if user_id not in self.user_genre_preferences:
            self.user_genre_preferences[user_id] = {}

        for genre in genres:
            if rating >= 4:  # Liked the genre
                self.user_genre_preferences[user_id][genre] = self.user_genre_preferences[user_id].get(genre, 0) + 3
            elif rating <= 2:  # Disliked the genre
                self.user_genre_preferences[user_id][genre] = self.user_genre_preferences[user_id].get(genre, 0) - 3


    def _select_movie(self, user_id):
        rated_movies = self.db.ratings.get(user_id, {})
        disliked = self.disliked_movies.get(user_id, set())

        # Get all available movies
        available_movies = [m for m in self.db.movies if m not in rated_movies and m not in disliked]

        if not available_movies:
            return None  # No more movies to recommend

        # Get user genre preferences
        preferred_genres = self.user_genre_preferences.get(user_id, {})

        # Identify disliked genres
        disliked_genres = {genre for genre, score in preferred_genres.items() if score < 0}

        # Store previous recommendations to avoid repeats
        prev_recommendations = set(self.db.recommendations.get(user_id, []))

        scored_movies = []

        for movie_id in available_movies:
            movie_data = self.db.movies[str(movie_id)]
            genres = movie_data["genres"].split('|')

            # **FILTER OUT DISLIKED GENRES COMPLETELY**
            if any(genre in disliked_genres for genre in genres):
                continue

            # Ensure diversity by avoiding previously recommended movies
            if movie_id in prev_recommendations:
                continue
            # Get average rating
            avg_rating = self.db.get_average_rating(movie_id) or 0

            # Calculate genre preference score
            genre_score = sum(preferred_genres.get(genre, 0) for genre in genres)

            # Final ranking score (weighted combination of genre and rating)
            final_score = genre_score + avg_rating  

            scored_movies.append((final_score, movie_id))

        # If no valid movies remain, return None
        if not scored_movies:
            return None

        # Sort movies by score (highest first)
        scored_movies.sort(reverse=True, key=lambda x: x[0])

        # Exploration vs. Exploitation
        dynamic_epsilon = max(0.1, self.epsilon - (len(rated_movies) / 1000))

        if random.uniform(0, 1) < dynamic_epsilon:
            selected_movie = random.choice([m for _, m in scored_movies])  # Exploration
        else:
            selected_movie = scored_movies[0][1]  # Exploitation

        # Store the recommendation history
        self.db.recommendations[user_id].append(selected_movie)

        return selected_movie

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def GET(self, user_id):
        try:
            user_id = int(user_id)
            movie = self._select_movie(user_id)
            if movie is None:
                return {"result": "error", "message": "No unrated movies available"}
            return {"movie_id": movie, "result": "success"}
        except Exception as ex:
            cherrypy.response.status = 500
            return {"result": "error", "message": str(ex)}

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def PUT(self, user_id):
        try:
            user_id = int(user_id)
            data = json.loads(cherrypy.request.body.read().decode('utf-8'))
            movie_id = int(data.get('movie_id'))
            rating = int(data.get('rating'))
            
            self.db.ratings.setdefault(user_id, {})[movie_id] = rating
            self._update_q_value(user_id, movie_id, rating)
            
            if rating <= 2:
                self.disliked_movies.setdefault(user_id, set()).add(movie_id)
            self._update_user_genre_preferences(user_id, movie_id, rating)  

            # DEBUGGING: Print disliked genres
            # print(f"User {user_id} Disliked Genres: {self.user_genre_preferences[user_id]}")

            return {"result": "success", "rating": rating}
        except Exception as ex:
            return {"result": "error", "message": str(ex)}
