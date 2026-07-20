"""
خدمة LangGraph — النسخة الأولية (v1).

الهدف من هذا الملف حاليًا: بناء الهيكل الأساسي (skeleton) الذي سيتم تطويره لاحقًا
ليصبح Agent حقيقي منفّذ للمهام (ينشر بوستات، يرد على تعليقات، إلخ).

في هذه النسخة:
- create_agent(employee): يبني StateGraph بسيط لكل موظف ويخزّنه في registry
  داخلي في الذاكرة (in-memory)، مفتاحه id الموظف.
- hire_agent(employee): ينفّذ "تشغيلة تعريفية" (bootstrap run) واحدة للتأكد
  أن الـ Agent يعمل بنجاح عند التوظيف، ويسجل ذلك في الـ logs.
- run_agent(employee_id, task_input): ينفّذ الـ graph الخاص بموظف معين بمُدخل معين.
  هذا هو الذي سيُستدعى لاحقًا من الـ Scheduler/Worker لتنفيذ المهام الفعلية.

ملاحظة للتوسع المستقبلي:
سيتم استبدال العقدة الواحدة الحالية (`agent_node`) بعدة عقد متخصصة (تخطيط،
تنفيذ الأداة/tool call، مراجعة الموافقة، تسجيل النشاط...) وربطها بحواف
شرطية (conditional edges) حسب نوع المهمة ومتطلبات الموافقة.
"""

import uuid
from typing import Any, Optional, TypedDict

from langgraph.graph import END, StateGraph

from models.employee import Employee
from utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict, total=False):
    """الحالة (State) التي تنتقل بين عُقد الـ graph."""

    employee_id: str
    employee_name: str
    role: str
    goal: str
    responsibilities: list[str]
    task_input: Optional[dict[str, Any]]
    result: Optional[str]


def _agent_node(state: AgentState) -> AgentState:
    """
    العقدة الوحيدة حاليًا في الـ graph.

    في النسخة الحالية هي لا تستدعي أي LLM فعليًا لتنفيذ مهمة — فقط تُثبت أن
    الـ pipeline يعمل من البداية للنهاية. سيتم استبدال هذا لاحقًا باستدعاء
    LLM حقيقي + tool calls حسب نوع المهمة.
    """
    logger.info(
        "Agent node executing for employee '%s' (role=%s) with task_input=%s",
        state.get("employee_name"),
        state.get("role"),
        state.get("task_input"),
    )

    state["result"] = (
        f"تم استلام المهمة بنجاح بواسطة الموظف '{state.get('employee_name')}'. "
        "التنفيذ الفعلي للمهمة سيتم تطويره في نسخة لاحقة من LangGraph agent."
    )
    return state


def _build_graph():
    """يبني ويُجمّع (compile) StateGraph بسيط لكل موظف."""
    graph_builder = StateGraph(AgentState)
    graph_builder.add_node("agent", _agent_node)
    graph_builder.set_entry_point("agent")
    graph_builder.add_edge("agent", END)
    return graph_builder.compile()


class LangGraphService:
    """
    يدير دورة حياة الـ Agents المبنية على LangGraph لكل موظف.

    الـ registry هنا في الذاكرة (in-memory dict) لأغراض الـ MVP فقط.
    في الإنتاج الحقيقي، يُفضّل استبداله بآلية تخزين/استرجاع تدعم إعادة
    التشغيل (persistence) عبر LangGraph checkpointers أو تخزين خارجي.
    """

    def __init__(self) -> None:
        self._agents_registry: dict[str, Any] = {}

    def create_agent(self, employee: Employee) -> None:
        """يبني الـ graph الخاص بموظف معين ويخزّنه في الـ registry."""
        employee_key = str(employee.id)
        compiled_graph = _build_graph()
        self._agents_registry[employee_key] = compiled_graph
        logger.info("تم إنشاء LangGraph agent للموظف: id=%s name=%s", employee.id, employee.name)

    def hire_agent(self, employee: Employee) -> AgentState:
        """
        ينفّذ تشغيلة تعريفية (bootstrap run) عند توظيف الموظف، للتأكد أن
        الـ Agent جاهز للعمل فعليًا.
        """
        employee_key = str(employee.id)
        if employee_key not in self._agents_registry:
            self.create_agent(employee)

        initial_state: AgentState = {
            "employee_id": employee_key,
            "employee_name": employee.name,
            "role": employee.role,
            "goal": employee.goal,
            "responsibilities": employee.responsibilities,
            "task_input": {"type": "bootstrap_check"},
        }

        compiled_graph = self._agents_registry[employee_key]
        final_state = compiled_graph.invoke(initial_state)

        logger.info(
            "تم تشغيل الفحص التعريفي (bootstrap) لموظف id=%s بنجاح", employee.id
        )
        return final_state

    def run_agent(
        self, employee: Employee, task_input: Optional[dict[str, Any]] = None
    ) -> AgentState:
        """
        ينفّذ الـ graph الخاص بموظف معين مع مُدخل مهمة معين.

        هذه هي نقطة الدخول التي سيستخدمها الـ Scheduler/Worker لاحقًا لتشغيل
        مهام حقيقية (نشر بوست، الرد على تعليق، توليد تقرير...).
        """
        employee_key = str(employee.id)
        if employee_key not in self._agents_registry:
            self.create_agent(employee)

        state: AgentState = {
            "employee_id": employee_key,
            "employee_name": employee.name,
            "role": employee.role,
            "goal": employee.goal,
            "responsibilities": employee.responsibilities,
            "task_input": task_input or {},
        }

        compiled_graph = self._agents_registry[employee_key]
        return compiled_graph.invoke(state)


_langgraph_service_instance: "LangGraphService | None" = None


def get_langgraph_service() -> LangGraphService:
    """Singleton بسيط لخدمة LangGraph على مستوى التطبيق."""
    global _langgraph_service_instance
    if _langgraph_service_instance is None:
        _langgraph_service_instance = LangGraphService()
    return _langgraph_service_instance
