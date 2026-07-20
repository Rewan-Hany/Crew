"""
استثناءات مخصصة (Custom Exceptions) للمشروع.

بنستخدمها بدل ما نرمي HTTPException في كل مكان جوه الـ services،
عشان طبقة الـ services تفضل مستقلة عن FastAPI، والـ API layer هي
اللي بتترجم الاستثناء دا لـ HTTP response مناسب (شوف utils/error_handlers.py).
"""


class CrewException(Exception):
    """الأب لكل الاستثناءات المخصصة في المشروع."""

    def __init__(self, message: str, *, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class EmployeeNotFoundError(CrewException):
    """لما يتم البحث عن موظف بـ id مش موجود."""

    def __init__(self, employee_id: str):
        super().__init__(
            message=f"لم يتم العثور على موظف بالمعرف: {employee_id}",
            status_code=404,
        )


class EmployeeAlreadyHiredError(CrewException):
    """لما يتم محاولة توظيف موظف متوظف بالفعل."""

    def __init__(self, employee_id: str):
        super().__init__(
            message=f"الموظف {employee_id} تم توظيفه بالفعل.",
            status_code=409,
        )


class GeminiServiceError(CrewException):
    """أي خطأ يحدث أثناء التواصل مع Gemini API أو تحليل ردّه."""

    def __init__(self, message: str):
        super().__init__(
            message=f"حدث خطأ أثناء التواصل مع Gemini: {message}",
            status_code=502,
        )


class InvalidEmployeeSpecError(CrewException):
    """لما رد Gemini لا يطابق الـ schema المطلوب لمواصفات الموظف."""

    def __init__(self, message: str):
        super().__init__(
            message=f"مواصفات الموظف الناتجة غير صالحة: {message}",
            status_code=422,
        )


class InvalidEmployeeStatusError(CrewException):
    """لما يتم إرسال قيمة حالة غير مسموح بها لموظف."""

    def __init__(self, invalid_value: str, allowed_values: list[str]):
        super().__init__(
            message=(
                f"الحالة '{invalid_value}' غير صالحة. "
                f"القيم المسموح بها: {', '.join(allowed_values)}"
            ),
            status_code=422,
        )


# ---------------------------------------------------------------------------
# استثناءات Authentication / Users
# ---------------------------------------------------------------------------
class UserAlreadyExistsError(CrewException):
    """لما يتم محاولة التسجيل ببريد إلكتروني مستخدم بالفعل."""

    def __init__(self, email: str):
        super().__init__(
            message=f"يوجد مستخدم مسجّل بالفعل بالبريد الإلكتروني: {email}",
            status_code=409,
        )


class InvalidCredentialsError(CrewException):
    """لما تكون بيانات تسجيل الدخول (بريد/كلمة مرور) غير صحيحة."""

    def __init__(self):
        super().__init__(
            message="البريد الإلكتروني أو كلمة المرور غير صحيحة.",
            status_code=401,
        )


class InvalidTokenError(CrewException):
    """لما يكون JWT token غير صالح، منتهي الصلاحية، أو موقّع بشكل خاطئ."""

    def __init__(self, message: str = "توكن الدخول غير صالح أو منتهي الصلاحية."):
        super().__init__(message=message, status_code=401)


class UserNotFoundError(CrewException):
    """لما يتم البحث عن مستخدم بـ id/email غير موجود."""

    def __init__(self, identifier: str):
        super().__init__(
            message=f"لم يتم العثور على مستخدم: {identifier}",
            status_code=404,
        )


class InactiveUserError(CrewException):
    """لما يحاول مستخدم غير مُفعَّل (is_active=False) الدخول أو استخدام النظام."""

    def __init__(self):
        super().__init__(message="هذا الحساب غير مُفعَّل.", status_code=403)
