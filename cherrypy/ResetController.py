import cherrypy
import json

class ResetController:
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
    def PUT(self):
        """Resets all movie data to the original state by reloading the data files."""
        self.db.load_data()
        return {"result": "success"}
