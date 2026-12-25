from libs.exception import BaseHTTPException


class FileOperationError(BaseHTTPException):
    error_code = 'file_operation_error'
    description = '文件操作失败'
    code = 400


class FileAnalysisError(BaseHTTPException):
    error_code = 'file_analysis_error'
    description = '文件解析失败'
    code = 400