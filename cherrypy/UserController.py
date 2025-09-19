import cherrypy
import json

class UserController:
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
    def GET(self, user_id=None):
        """Handles GET requests to retrieve a user by ID or all users."""
        if user_id:
            user = self.db.get_user_by_id(user_id)
            if user["result"] == "success":
                return user["user"]  # Return the user data directly
            else:
                cherrypy.response.status = 404
                return {"result": "error", "message": "User not found"}
        else:
            return {"result": "success", "users": list(self.db.users.values())}

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def POST(self):
        """Handles POST requests to add a new user."""
        try:
            raw_data = cherrypy.request.body.read().decode('utf-8')
            data = json.loads(raw_data)
        except (ValueError, json.JSONDecodeError):
            cherrypy.response.status = 400
            return {"result": "error", "message": "Invalid JSON data"}

        result = self.db.add_user(data["gender"], data["occupation"], data["age"], data["zipcode"])
        cherrypy.response.status = 201
        return result

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def PUT(self, user_id):
        """Handles PUT requests to update an existing user."""
        if not user_id or user_id not in self.db.users:
            cherrypy.response.status = 404
            return {"result": "error", "message": "User not found"}

        try:
            raw_data = cherrypy.request.body.read().decode('utf-8')
            data = json.loads(raw_data)
        except (ValueError, json.JSONDecodeError):
            cherrypy.response.status = 400
            return {"result": "error", "message": "Invalid JSON data"}

        self.db.users[user_id].update({
            "gender": data.get("gender", self.db.users[user_id]["gender"]),
            "occupation": data.get("occupation", self.db.users[user_id]["occupation"]),
            "age": data.get("age", self.db.users[user_id]["age"]),
            "zipcode": data.get("zipcode", self.db.users[user_id]["zipcode"])
        })

        return {"result": "success"}

    @cherrypy.expose
    @cherrypy.tools.json_out()
    def DELETE(self, user_id=None):
        """Handles DELETE requests to remove a user by ID or all users."""
        if user_id:
            if user_id in self.db.users:
                del self.db.users[user_id]
                return {"result": "success"}
            else:
                cherrypy.response.status = 404
                return {"result": "error", "message": "User not found"}
        else:
            self.db.users.clear()
            return {"result": "success"}
