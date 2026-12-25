import json

from flask_restful import Resource, marshal, reqparse
from flask import Flask, request, jsonify
from controllers.console import api
from flask import request
from services.excel.excel_service import ExcelService

from werkzeug.datastructures import FileStorage


class InputExcelApi(Resource):
    def post(self):
        '''
        导入excel文件测试接口
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('file', type=FileStorage, required=False, location='files')
        parser.add_argument('platforms', type=str, required=False, location='form')
        parser.add_argument('input_max_numbers', type=str, required=False, location='form',default=None)

        input_max_numbers = parser.parse_args().get('input_max_numbers')
        file = parser.parse_args().get('file')
        platforms = parser.parse_args().get('platforms', None)
        platforms = platforms.split(',')

        # todo:修改为异步导入
        ExcelService.input(file, platforms,input_max_numbers)

        return jsonify({
            'code': 0,
            'message': 'success'
        })


class OutputExcelApi(Resource):
    def get(self):
        '''
        导出excel文件接口
        '''

        output_file = ExcelService.output()

        return jsonify({
            'code': 0,
            'message': 'success',
            'file': str(output_file)
        })


api.add_resource(InputExcelApi, '/input')
api.add_resource(OutputExcelApi, '/output')
