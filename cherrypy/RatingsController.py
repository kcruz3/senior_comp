import cherrypy
import json
from decimal import Decimal

class RatingsController:
    exposed = True

    def __init__(self, db):
        self.db = db

    @cherrypy.expose
    def OPTIONS(self, *args, **kwargs):
        cherrypy.response.headers["Access-Control-Allow-Origin"] = "*"
        cherrypy.response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
        return ""

    from decimal import Decimal

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def GET(self, movie_id):
        try:
            movie_id = int(movie_id)  # Ensure movie_id is an integer
            total = 0
            count = 0

            # Check if the movie exists in ratings_data
            if movie_id not in self.db.ratings:
                cherrypy.response.status = 404
                return {"result": "error", "message": f"No ratings found for movie {movie_id}"}

            # Calculate the total and count for the ratings
            for user, rating in self.db.ratings[movie_id].items():
                total += int(rating)
                count += 1

            # Calculate the average rating
            average = float(total) / float(count) if count > 0 else 0

            # Prepare the response
            return {
                'movie_id': movie_id,
                'rating': average,
                'result': 'success'
            }

        except Exception as ex:
            # Handle unexpected errors
            cherrypy.response.status = 500
            return {"result": "error", "message": str(ex)}
