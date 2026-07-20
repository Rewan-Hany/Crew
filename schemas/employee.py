"""
Pydantic Schemas الخاصة بالموظف.

بنفرّق بين:
- Schemas الخاصة بالـ API (الطلبات والردود اللي بتتبادل مع الفرونت إند)
- الـ Schema اللي Gemini المفروض يرجعها (EmployeeSpec) — هي دي الـ "عقد" (contract)
  بين الـ prompt وبين الكود، فلو غيّرت حاجة هنا لازم تغيّرها في prompts/create_employee.txt.
"""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from models.employee import EmployeeStatus


# ---------------------------------------------------------------------------
# طلب إنشاء موظف (Input من صاحب الشركة)
# ---------------------------------------------------------------------------
class EmployeeCreateRequest(BaseModel):
    """الطلب اللي بيوصل من الفرونت إند لإنشاء موظف جديد من وصف طبيعي بالعربي."""

    description: str = Field(
        ...,
        min_length=10,
        max_length=4000,
        description="وصف الموظف المطلوب باللغة العربية",
        examples=[
            "عايز موظف سوشيال ميديا لشركة ملابس، ينزل بوست يوميًا الساعة 10 صباحًا، "
            "يرد على التعليقات، يرسل تقريرًا يوميًا، ولا ينشر أي إعلان مهم إلا بعد موافقتي."
        ],
    )

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("الوصف لا يمكن أن يكون فارغًا")
        return value.strip()


# ---------------------------------------------------------------------------
# مواصفات الموظف الناتجة من Gemini — هذا هو الـ JSON schema الذي يجب
# على الـ prompt الالتزام به بالحرف الواحد.
# ---------------------------------------------------------------------------
class EmployeeSpec(BaseModel):
    """المواصفات المنظّمة للموظف كما يجب أن يُرجعها Gemini بصيغة JSON."""

    name: str = Field(..., description="اسم الموظف (مقترح من Gemini إن لم يُذكر صراحة)")
    department: str = Field(..., description="القسم الذي ينتمي إليه الموظف، مثل Marketing")
    role: str = Field(..., description="المسمى الوظيفي، مثل Social Media Employee")
    goal: str = Field(..., description="الهدف الأساسي لهذا الموظف")
    responsibilities: List[str] = Field(default_factory=list, description="قائمة المسؤوليات")
    daily_tasks: List[str] = Field(default_factory=list, description="المهام اليومية")
    weekly_tasks: List[str] = Field(default_factory=list, description="المهام الأسبوعية")
    required_tools: List[str] = Field(
        default_factory=list, description="الأدوات/الـ APIs التي يحتاجها الموظف للعمل"
    )
    permissions: List[str] = Field(
        default_factory=list, description="الصلاحيات المطلوبة، مثل facebook_publish"
    )

    model_config = ConfigDict(extra="ignore")


# ---------------------------------------------------------------------------
# رد الـ API الخاص بالموظف
# ---------------------------------------------------------------------------
class EmployeeResponse(BaseModel):
    """تمثيل الموظف كما يُعاد للـ Frontend."""

    id: uuid.UUID
    name: str
    department: str
    role: str
    goal: str
    responsibilities: List[str]
    daily_tasks: List[str]
    weekly_tasks: List[str]
    required_tools: List[str]
    permissions: List[str]
    status: EmployeeStatus
    raw_description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    hired_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class EmployeeHireRequest(BaseModel):
    """الطلب الخاص بتوظيف (تفعيل) موظف موجود مسبقًا."""

    employee_id: uuid.UUID = Field(..., description="معرف الموظف المطلوب توظيفه")


class EmployeeStatusUpdateRequest(BaseModel):
    """طلب تحديث حالة موظف عبر PATCH /employees/{id}/status."""

    status: EmployeeStatus = Field(
        ...,
        description="الحالة الجديدة للموظف: pending / hired / paused / archived",
    )


class EmployeeListResponse(BaseModel):
    total: int
    items: List[EmployeeResponse]


# ---------------------------------------------------------------------------
# غلاف عام موحّد لكل ردود الـ API (نجاح/فشل)
# ---------------------------------------------------------------------------
class APIResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
