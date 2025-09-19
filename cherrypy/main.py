import cherrypy
from MovieController import MovieController
from UserController import UserController
from RecController import RecController
from RatingsController import RatingsController
from ResetController import ResetController
from database import MovieDatabase

def CORS():
    cherrypy.response.headers["Access-Control-Allow-Origin"] = "*"
    cherrypy.response.headers["Access-Control-Allow-Methods"] = "GET, PUT, POST, DELETE, OPTIONS"
    cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"

cherrypy.tools.CORS = cherrypy.Tool('before_finalize', CORS)

def start_service():
    db = MovieDatabase()
    db.load_data()

    dispatcher = cherrypy.dispatch.RoutesDispatcher()

    movie = MovieController(db)
    user = UserController(db)
    rec = RecController(db)
    ratings = RatingsController(db)
    reset = ResetController(db)

    # Movie Routes
    dispatcher.connect('movies_get', '/movies/', controller=movie, action='GET', conditions=dict(method=['GET']))
    dispatcher.connect('movies_get_item', '/movies/:movie_id', controller=movie, action='GET_ITEM', conditions=dict(method=['GET']))
    dispatcher.connect('movies_put_item', '/movies/:movie_id', controller=movie, action='PUT_ITEM', conditions=dict(method=['PUT']))
    dispatcher.connect('movies_post', '/movies/', controller=movie, action='POST', conditions=dict(method=['POST']))
    dispatcher.connect('movies_delete', '/movies/', controller=movie, action='DELETE', conditions=dict(method=['DELETE']))
    dispatcher.connect('movies_delete_item', '/movies/:movie_id', controller=movie, action='DELETE_ITEM', conditions=dict(method=['DELETE']))
    dispatcher.connect('movies_options', '/movies/:movie_id', controller=movie, action='OPTIONS', conditions=dict(method=['OPTIONS']))

    # User Routes
    dispatcher.connect('users_get', '/users/', controller=user, action='GET', conditions=dict(method=['GET']))
    dispatcher.connect('users_get_item', '/users/:user_id', controller=user, action='GET', conditions=dict(method=['GET']))
    dispatcher.connect('users_put_item', '/users/:user_id', controller=user, action='PUT', conditions=dict(method=['PUT']))
    dispatcher.connect('users_post', '/users/', controller=user, action='POST', conditions=dict(method=['POST']))
    dispatcher.connect('users_delete', '/users/', controller=user, action='DELETE', conditions=dict(method=['DELETE']))
    dispatcher.connect('users_delete_item', '/users/:user_id', controller=user, action='DELETE', conditions=dict(method=['DELETE']))
    dispatcher.connect('users_options', '/users/:user_id', controller=user, action='OPTIONS', conditions=dict(method=['OPTIONS']))

    # Recommendations Routes
    dispatcher.connect('rec_delete_all', '/recommendations/', controller=rec, action='DELETE', conditions=dict(method=['DELETE']))
    dispatcher.connect('rec_get_item', '/recommendations/:user_id', controller=rec, action='GET', conditions=dict(method=['GET']))
    dispatcher.connect('rec_put_item', '/recommendations/:user_id', controller=rec, action='PUT', conditions=dict(method=['PUT']))
    dispatcher.connect('rec_options', '/recommendations/:user_id', controller=rec, action='OPTIONS', conditions=dict(method=['OPTIONS']))

    # Ratings Route
    dispatcher.connect('ratings_get', '/ratings/:movie_id', controller=ratings, action='GET', conditions=dict(method=['GET']))
    dispatcher.connect('ratings_options', '/ratings/:movie_id', controller=ratings, action='OPTIONS', conditions=dict(method=['OPTIONS']))

    # Reset Route
    dispatcher.connect('reset_put', '/reset/', controller=reset, action='PUT', conditions=dict(method=['PUT']))
    dispatcher.connect('reset_options', '/reset/', controller=reset, action='OPTIONS', conditions=dict(method=['OPTIONS']))

    # Configuration with CORS tool enabled
    conf = {
        'global': {
            'server.socket_host': 'student13.cse.nd.edu',
            'server.socket_port': 52014,
        },
        '/': {
            'request.dispatch': dispatcher,
            'tools.CORS.on': True,  
        }
    }

    cherrypy.config.update(conf)
    app = cherrypy.tree.mount(None, config=conf)
    cherrypy.quickstart(app)

if __name__ == '__main__':
    start_service()
