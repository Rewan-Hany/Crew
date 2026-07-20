"""
طبقة الـ CRUD (Create / Read / Update / Delete).

هذه الطبقة مسؤولة فقط عن الاستعلامات المباشرة على قاعدة البيانات (SQLAlchemy)
بدون أي منطق عمل (Business Logic) — منطق العمل موجود في طبقة services/.

ملاحظة: services/employee_service.py يحتوي حاليًا على استعلاماته الخاصة
(تم إنشاؤه قبل إضافة هذه الطبقة) وتم الإبقاء عليه كما هو حفاظًا على الاستقرار
وعدم كسر أي كود يعمل بالفعل. أي كيان جديد (Users, ActivityLog, UserSettings)
يستخدم طبقة الـ CRUD هذه بشكل كامل.
"""

from crud.activity_log import ActivityLogCRUD
from crud.employee import EmployeeStatsCRUD
from crud.user import UserCRUD
from crud.user_settings import UserSettingsCRUD

__all__ = [
    "ActivityLogCRUD",
    "EmployeeStatsCRUD",
    "UserCRUD",
    "UserSettingsCRUD",
]
