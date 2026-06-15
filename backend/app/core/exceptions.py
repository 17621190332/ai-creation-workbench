from typing import Any


class AppException(Exception):
    """应用基础异常。"""

    def __init__(self, detail: str = "服务器内部错误", code: str = "INTERNAL_ERROR"):
        self.detail = detail
        self.code = code
        super().__init__(self.detail)


class UnauthorizedException(AppException):
    """401 未授权异常。"""

    def __init__(self, detail: str = "未授权访问", code: str = "UNAUTHORIZED"):
        super().__init__(detail=detail, code=code)


class ForbiddenException(AppException):
    """403 禁止访问异常。"""

    def __init__(self, detail: str = "禁止访问", code: str = "FORBIDDEN"):
        super().__init__(detail=detail, code=code)


class NotFoundException(AppException):
    """404 资源未找到异常。"""

    def __init__(self, detail: str = "资源不存在", code: str = "NOT_FOUND"):
        super().__init__(detail=detail, code=code)


class InternalServerException(AppException):
    """500 服务器内部异常。"""

    def __init__(self, detail: str = "服务器内部错误", code: str = "INTERNAL_ERROR"):
        super().__init__(detail=detail, code=code)


class BadRequestException(AppException):
    """400 请求参数错误。"""

    def __init__(self, detail: str = "请求参数错误", code: str = "BAD_REQUEST"):
        super().__init__(detail=detail, code=code)


class ConflictException(AppException):
    """409 资源冲突异常。"""

    def __init__(self, detail: str = "资源冲突", code: str = "CONFLICT"):
        super().__init__(detail=detail, code=code)
