"""
خدمة التواصل مع Google Gemini API.

مسؤوليتها الوحيدة: تاخد وصف طبيعي بالعربي، تبعته لـ Gemini مع الـ system prompt
المناسب، وترجع EmployeeSpec متحقق منه (validated).
"""

import json
from pathlib import Path

import google.generativeai as genai
from pydantic import ValidationError

from config.settings import settings
from schemas.employee import EmployeeSpec
from utils.exceptions import GeminiServiceError, InvalidEmployeeSpecError
from utils.logger import get_logger

logger = get_logger(__name__)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
CREATE_EMPLOYEE_PROMPT_PATH = PROMPTS_DIR / "create_employee.txt"


class GeminiService:
    """Wrapper حول Google Gemini API مخصص لتوليد مواصفات الموظفين."""

    def __init__(self) -> None:
        if not settings.GEMINI_API_KEY:
            logger.warning(
                "GEMINI_API_KEY غير مضبوط في .env — استدعاءات Gemini ستفشل حتى يتم ضبطه."
            )
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self._model = genai.GenerativeModel(settings.GEMINI_MODEL)
        self._system_prompt = self._load_prompt(CREATE_EMPLOYEE_PROMPT_PATH)

    @staticmethod
    def _load_prompt(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError as exc:
            raise GeminiServiceError(
                f"ملف الـ prompt غير موجود في المسار: {path}"
            ) from exc

    @staticmethod
    def _extract_json(raw_text: str) -> dict:
        """
        يحاول استخراج أول كائن JSON صالح من رد Gemini، حتى لو حاط النص جوه
        ```json ... ``` code fence أو مسبوق/متبوع بنص إضافي رغم التعليمات.
        """
        text = raw_text.strip()

        # شيل أي code fences لو موجودة
        if text.startswith("```"):
            text = text.strip("`")
            if text.lower().startswith("json"):
                text = text[4:]
            text = text.strip()

        # لو لسه فيه نص قبل/بعد الـ JSON، هات أول { لحد آخر }
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end < start:
            raise GeminiServiceError("لم يتم العثور على JSON صالح في رد Gemini")

        json_str = text[start : end + 1]

        try:
            return json.loads(json_str)
        except json.JSONDecodeError as exc:
            raise GeminiServiceError(f"فشل تحليل JSON من رد Gemini: {exc}") from exc

    def generate_employee_spec(self, description: str) -> EmployeeSpec:
        """
        النقطة الرئيسية: تاخد وصف الموظف بالعربي وترجع EmployeeSpec متحقق منه.
        """
        full_prompt = f"{self._system_prompt}\n\n{description.strip()}"

        logger.info("إرسال طلب إلى Gemini لتوليد مواصفات موظف جديد...")
        try:
            response = self._model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.4,
                    response_mime_type="application/json",
                ),
            )
        except Exception as exc:  # noqa: BLE001 - أي خطأ شبكة/API من مكتبة Gemini
            logger.exception("فشل استدعاء Gemini API")
            raise GeminiServiceError(str(exc)) from exc

        raw_text = getattr(response, "text", None)
        if not raw_text:
            raise GeminiServiceError("رد Gemini فارغ أو بدون نص قابل للقراءة")

        parsed_json = self._extract_json(raw_text)

        try:
            spec = EmployeeSpec.model_validate(parsed_json)
        except ValidationError as exc:
            logger.error("رد Gemini لا يطابق EmployeeSpec: %s", exc)
            raise InvalidEmployeeSpecError(str(exc)) from exc

        logger.info("تم توليد مواصفات الموظف بنجاح: %s (%s)", spec.name, spec.role)
        return spec


_gemini_service_instance: "GeminiService | None" = None


def get_gemini_service() -> GeminiService:
    """
    Singleton بسيط — بيمنعنا من عمل init جديد لـ genai في كل request
    (بيقرأ ملف الـ prompt وبيضبط الـ API key مرة واحدة بس).
    """
    global _gemini_service_instance
    if _gemini_service_instance is None:
        _gemini_service_instance = GeminiService()
    return _gemini_service_instance
