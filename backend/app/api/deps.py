from typing import Optional

from fastapi import Query


class PaginationParams:
    """通用分页参数依赖。"""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    ):
        self.page = page
        self.page_size = page_size
        self.offset = (page - 1) * page_size

    @property
    def limit(self) -> int:
        return self.page_size


class CommonQueryParams:
    """通用查询参数依赖。"""

    def __init__(
        self,
        q: Optional[str] = Query(None, description="搜索关键词"),
        sort_by: Optional[str] = Query(None, description="排序字段"),
        sort_order: str = Query("desc", regex="^(asc|desc)$", description="排序方向"),
    ):
        self.q = q
        self.sort_by = sort_by
        self.sort_order = sort_order
