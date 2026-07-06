from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime, timezone
from fastapi.responses import JSONResponse

app = FastAPI()

class CourseSchema(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)
    status: str
    created_at: str

class APIResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[Any]= None
    timestampt: str
    path: str

def success_response(req: Request, status_code: int, message: str, data: Any, path: str):
    return JSONResponse(
        status_code=status_code,
        content=APIResponse(
            statusCode=status_code,
            message=message,
            data=data,
            error=None,
            timestampt=datetime.now(timezone.utc).isoformat(),
            path=path
        ).model_dump()
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(req: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content = APIResponse(
            statusCode=exc.status_code,
            message="Thất bại!",
            data=None,
            error=exc.detail,
            timestampt=datetime.now(timezone.utc).isoformat(),
            path=req.url.path
        ).model_dump()
    )
# courses_db = []
courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]

@app.get("/courses", tags=["Courses Manager"], status_code=status.HTTP_200_OK)
def get_courses(req: Request):
    if not courses_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Danh sách khóa học hiện đang trống!"
        )
    return success_response(req, status.HTTP_200_OK, "Lấy thông tin khóa học thành công!", courses_db, req.url.path)

@app.post("/courses", tags=["Courses Manager"], status_code=status.HTTP_201_CREATED)
def add_courses(req: Request, course: CourseSchema):
    c_id = max((c["id"] for c in courses_db), default=0) + 1
    new_course = {
        "id": c_id,
        "course_name": course.course_name,
        "duration_hours": course.duration_hours,
        "price": course.price,
        "status": "active",
        "created-at": datetime.now(timezone.utc).isoformat()
    }
    course_name_list = [c['course_name'] for c in courses_db]
    if new_course['course_name'] in course_name_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ERR-EDU-01: Course name duplicates an existing record in memory array."
        )
    courses_db.append(new_course)
    return success_response(req, status.HTTP_201_CREATED, "Tạo mới khóa học thành công!", new_course, req.url.path)

@app.delete("/courses/{course_id}", tags=["Courses Manager"], status_code=status.HTTP_200_OK)
def delete_course(req: Request, course_id: int):
    course = next((c for c in courses_db if course_id == c['id']), None)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ERR-EDU-02: Target course ID can not be found."
        )
    courses_db.remove(course)
    return success_response(req, status.HTTP_200_OK,  "Xóa khóa học thành công!", None, req.url.path)