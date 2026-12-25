from libs.exception import BaseHTTPException


class DatabaseOperationError(BaseHTTPException):
    error_code = 'database_operation_error'
    description = '数据库操作失败'
    code = 400


class DataNotFoundError(BaseHTTPException):
    error_code = 'data_not_found_error'
    description = '数据未找到'
    code = 400
