class AppException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundError(AppException):
    def __init__(self, message: str = '资源不存在'):
        super().__init__(message, status_code=404)


class ValidationError(AppException):
    def __init__(self, message: str = '请求参数错误'):
        super().__init__(message, status_code=422)


class FileTooLargeError(AppException):
    def __init__(self, max_size_mb: int):
        super().__init__(f'文件大小超过限制（最大 {max_size_mb}MB）', status_code=413)


class FileTypeError(AppException):
    def __init__(self, allowed_types: str):
        super().__init__(f'不支持的文件类型，请上传 {allowed_types}', status_code=415)
