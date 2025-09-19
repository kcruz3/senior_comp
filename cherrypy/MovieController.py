import cherrypy
import json

class MovieController:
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

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def GET(self, movie_id=None):
        """Handles GET requests for all movies or a specific movie by ID."""
        if movie_id:
            movie = self.db.get_movie_by_id(str(movie_id))
            if movie["result"] == "success":
                return movie
            else:
                cherrypy.response.status = 404
                return {"result": "error", "message": "Movie not found"}
        else:
            return self.db.get_all_movies()

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def GET_ITEM(self, movie_id):
        """Handles GET requests to retrieve a specific movie by ID."""
        movie = self.db.get_movie_by_id(movie_id)
        if movie["result"] == "success":
            return movie["movie"]
        else:
            cherrypy.response.status = 404
            return {"result": "error", "message": "Movie not found"}

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def POST(self):
        """Handles POST requests to add a new movie."""
        try:
            raw_data = cherrypy.request.body.read().decode('utf-8')
            data = json.loads(raw_data)
        except (ValueError, json.JSONDecodeError):
            cherrypy.response.status = 400
            return {"result": "error", "message": "Invalid JSON data"}

        result = self.db.add_movie(data["title"], data["genres"])
        result['id'] = int(result['id'])
        cherrypy.response.status = 201
        return result

    @cherrypy.tools.json_in()
    @cherrypy.tools.json_out()
    @cherrypy.expose
    def PUT(self, movie_id):
        """Handles PUT requests to update an existing movie."""
        movie_id = str(movie_id)
        if not movie_id or movie_id not in self.db.movies:
            cherrypy.response.status = 404
            return {"result": "error", "message": "Movie not found"}

        data = cherrypy.request.json
        self.db.movies[movie_id].update({
            "title": data.get("title", self.db.movies[movie_id]["title"]),
            "genres": data.get("genres", self.db.movies[movie_id]["genres"])
        })

        return {"result": "success"}

    @cherrypy.tools.json_out()
    def DELETE(self):
        self.db.movies.clear()
        return {"result": "success"}

    @cherrypy.tools.json_out()
    def DELETE_ITEM(self, movie_id):
        if movie_id in self.db.movies:
            del self.db.movies[movie_id]
            return {"result": "success"}
        else:
            cherrypy.response.status = 404
            return {"result": "error", "message": "Movie not found"}

    @cherrypy.tools.json_out()
    def PUT_ITEM(self, movie_id):
        if movie_id not in self.db.movies:
            cherrypy.response.status = 404
            return {"result": "error", "message": "Movie not found"}

        try:
            raw_data = cherrypy.request.body.read().decode('utf-8')
            data = json.loads(raw_data)
        except (ValueError, json.JSONDecodeError):
            cherrypy.response.status = 400
            return {"result": "error", "message": "Invalid JSON data"}

        self.db.movies[movie_id].update({
            "title": data.get("title", self.db.movies[movie_id]["title"]),
            "genres": data.get("genres", self.db.movies[movie_id]["genres"])
        })
        return {"result": "success"}