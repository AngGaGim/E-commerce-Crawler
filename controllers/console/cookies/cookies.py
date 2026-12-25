from controllers.console import api

from flask_restful import Resource



class TBCookieApi(Resource):
    def post(self):
        '''
        添加淘宝cookie
        :return:
        '''
        pass

class JDCookieApi(Resource):
    def post(self):
        '''
        添加京东cookie
        :return:
        '''
        pass


class CookieTestApi(Resource):
    def post(self):
        '''
        测试cookie添加
        :return:
        '''
        pass

api.add_resource(JDCookieApi, '/add_cookie/tb')
api.add_resource(TBCookieApi, '/add_cookie/tb')
api.add_resource(CookieTestApi, '/cookie_test')
