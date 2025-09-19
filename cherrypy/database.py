#database.py
from collections import defaultdict
from decimal import Decimal
import json


class MovieDatabase:
    def __init__(self):
        self.movies = {}
        self.users = {}
        self.ratings = {}
        self.images = {}
        self.recommendations = defaultdict(list)
        self.user_ratings = {}
        self.load_data()

    def load_data(self):
        self.load_movies()
        self.load_users()
        self.load_images()
        self.load_ratings()

    def load_movies(self):
        with open('./data/movies.dat', 'r') as movies:
            for line in movies:
                try:
                    # Split the line based on '::'
                    movie_id, title, genres = line.strip().split('::')
                    # Store the movie details in the movies dictionary
                    self.movies[movie_id] = {
                        "id": int(movie_id),
                        "title": title,
                        "genres": genres
                    }
                except ValueError:
                    print(f"Skipping malformed line in movies.dat: {line.strip()}")

    def load_users(self):
        with open('./data/users.dat', 'r') as f:
            for line in f:
                try:
                    user_id, gender, age, occupation, zipcode = line.strip().split("::")
                    self.users[user_id] = {
                        "id": int(user_id),
                        "gender": gender,
                        "age": int(age),
                        "occupation": int(occupation),
                        "zipcode": zipcode
                    }
                except ValueError:
                    print(f"Skipping malformed line in users.dat: {line.strip()}")

    def get_all_users(self):
        return {
            "users": list(self.users.values()),
            "result": "success"
        }

    def delete_user(self, user_id):
        if user_id in self.users:
            del self.users[user_id]
            return {"result": "success"}
        return {"result": "error", "message": "User not found"}

    def add_user(self, gender, occupation, age, zipcode):
        new_id = str(max(map(int, self.users.keys())) + 1 if self.users else 1)
        self.users[new_id] = {
            "id": int(new_id),
            "gender": gender,
            "occupation": occupation,
            "age": age,
            "zipcode": zipcode
        }
        return {
            "result": "success",
            "id": int(new_id)
        }

    def get_user_by_id(self, user_id):
        user = self.users.get(user_id)
        if user:
            return {
                "result": "success",
                "user": user
            }
        return {
            "result": "error",
            "message": "User not found"
        }

    def load_images(self):
        with open('./data/images.dat', 'r') as f:
            for line in f:
                try:
                    parts = line.strip().split("::")
                    if len(parts) >= 3:
                        movie_id, _, filename = parts
                        self.images[movie_id] = filename
                except ValueError:
                    print(f"Skipping malformed line in images.dat: {line.strip()}")

    def load_ratings(self):
        with open('./data/ratings.dat', 'r') as ratings:
            for line in ratings:
                line_data = line.strip().split('::')
                user = int(line_data[0])          # Extract user ID
                movie_id = int(line_data[1])      # Extract movie ID
                rate = int(line_data[2])          # Extract rating

                # Populate the ratings_data dictionary
                if movie_id in self.ratings:
                    self.ratings[movie_id][user] = rate
                else:
                    self.ratings[movie_id] = {user: rate}

    def get_average_rating(self, movie_id):
        """Calculates the average rating for a movie."""
        if movie_id in self.ratings and self.ratings[movie_id]:
            total = sum(rating["rating"] for rating in self.ratings[movie_id])
            count = len(self.ratings[movie_id])
            return total / count
        return None

    def get_all_movies(self):
        return {
            "movies": list(self.movies.values()),
            "result": "success"
        }

    def get_movie_by_id(self, movie_id):
        movie = self.movies.get(movie_id)
        if movie:
            movie["img"] = self.images.get(movie_id, "")
            return {
                "movie": movie,
                "result": "success"
            }
        return {
            "result": "error",
            "message": "Movie not found"
        }

    def del_movies(self):
        self.movies.clear()
        return {
            "result": "success"
        }

    def delete_movie(self, movie_id):
        if movie_id in self.movies:
            del self.movies[movie_id]
            return {
                "result": "success"
            }
        return {
            "result": "error",
            "message": "Movie not found"
        }

    def add_movie(self, title, genres):
        new_id = str(max(map(int, self.movies.keys())) + 1 if self.movies else 1)
        self.movies[new_id] = {
            "id": int(new_id),
            "title": title,
            "genres": genres
        }
        return {
            "result": "success",
            "id": new_id
        }
    
    def get_recommendations_for_user(self, user_id):
        """Retrieve recommendations for a given user."""
        if user_id in self.recommendations:
            # Format each recommendation as a dictionary with movie_id and rating
            return [{"movie_id": movie_id, "rating": rating} for movie_id, rating in self.recommendations[user_id].items()]
        else:
            return None

    def update_recommendations_for_user(self, user_id, recommendations):
        """Update recommendations for a user."""
        if user_id not in self.recommendations:
            self.users[user_id] = {}

        for recommendation in recommendations:
            movie_id = recommendation.get("movie_id")
            rating = recommendation.get("rating")
            if movie_id and rating is not None:
                self.recommendations[user_id][movie_id] = rating

        return {"result": "success", "message": "Recommendations updated"}
    
    def get_average_rating_rec(self, movie_id):
        """Calculate average rating for a specific movie with high precision."""
        ratings = self.ratings.get(str(movie_id), [])
        if not ratings:
            return 0
        total_rating = sum(Decimal(entry["rating"]) for entry in ratings)
        return float(total_rating / len(ratings)-2)

    def get_user_ratings(self, user_id):
        """Retrieve all ratings by a specific user."""
        user_id = str(user_id)
        user_ratings = []
        for movie_id, ratings_list in self.ratings.items():
            for rating_data in ratings_list:
                if rating_data["user_id"] == int(user_id):
                    user_ratings.append({"movie_id": int(movie_id), "rating": rating_data["rating"]})
        return user_ratings if user_ratings else None