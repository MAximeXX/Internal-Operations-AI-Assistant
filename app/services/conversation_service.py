import asyncio
import logging
from collections import defaultdict
from typing import TypedDict

from langgraph.graph import END, StateGraph

from app.agents.leave_agent import LeaveAgent
from app.agents.leave_extractor import (
    FallbackLeaveExtractor,
    LocalLeaveExtractor,
    OpenAILeaveExtractor,
)
from app.agents.policy_agent import PolicyAgent
from app.agents.router import IntentRouter, build_intent_router
from app.agents.state import ConversationState, InMemorySessionStore, SessionStore
from app.core.config import Settings
from app.models.chat import ChatResponse, Intent, IntentDecision
from app.rag.factory import build_policy_agent
from app.services.clock import SystemClock
from app.services.leave_api import DemoLeaveApiClient, HttpLeaveApiClient, LeaveApiClient

logger = logging.getLogger(__name__)

AMBIGUOUS_MESSAGE = (
    "I can help with HR policy questions or submit a leave request. "
    'Try asking "How many annual leave days do I get?" or say "I want to apply for leave."'
)


class WorkflowState(TypedDict, total=False):
    message: str
    session_id: str
    conversation: ConversationState
    decision: IntentDecision
    response: ChatResponse


class ConversationService:
    def __init__(
        self,
        router: IntentRouter,
        policy_agent: PolicyAgent,
        leave_agent: LeaveAgent,
        store: SessionStore,
    ) -> None:
        self._router = router
        self._policy_agent = policy_agent
        self._leave_agent = leave_agent
        self._store = store
        self._session_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self._graph = self._build_graph()

    def _build_graph(self) -> object:
        graph = StateGraph(WorkflowState)
        graph.add_node("route", self._route)
        graph.add_node("policy", self._policy)
        graph.add_node("leave", self._leave)
        graph.add_node("ambiguous", self._ambiguous)
        graph.set_entry_point("route")
        graph.add_conditional_edges(
            "route",
            self._selected_workflow,
            {
                Intent.POLICY.value: "policy",
                Intent.LEAVE.value: "leave",
                Intent.AMBIGUOUS.value: "ambiguous",
            },
        )
        graph.add_edge("policy", END)
        graph.add_edge("leave", END)
        graph.add_edge("ambiguous", END)
        return graph.compile()

    async def handle(self, session_id: str, message: str) -> ChatResponse:
        async with self._session_locks[session_id]:
            conversation = await self._store.get(session_id)
            result = await self._graph.ainvoke(
                {
                    "session_id": session_id,
                    "message": message,
                    "conversation": conversation,
                }
            )
            await self._store.save(session_id, result["conversation"])
            return result["response"]

    async def _route(self, state: WorkflowState) -> dict[str, IntentDecision]:
        decision = await self._router.route(state["message"], state["conversation"])
        logger.info(
            "Conversation routed",
            extra={
                "session_id": state["session_id"],
                "agent": decision.intent.value,
            },
        )
        return {"decision": decision}

    @staticmethod
    def _selected_workflow(state: WorkflowState) -> str:
        return state["decision"].intent.value

    async def _policy(self, state: WorkflowState) -> dict[str, object]:
        conversation = state["conversation"]
        conversation.current_intent = Intent.POLICY
        answer = await self._policy_agent.answer(state["message"])
        response = ChatResponse(
            message=answer.message,
            intent=Intent.POLICY,
            sources=answer.sources,
            error=answer.error,
        )
        return {"conversation": conversation, "response": response}

    async def _leave(self, state: WorkflowState) -> dict[str, object]:
        conversation = state["conversation"]
        turn = await self._leave_agent.handle(state["message"], conversation)
        response = ChatResponse(
            message=turn.message,
            intent=Intent.LEAVE,
            confirmation_required=turn.confirmation_required,
            leave_status=conversation.submission_status,
            success=turn.submitted,
            error=turn.error,
        )
        return {"conversation": conversation, "response": response}

    @staticmethod
    async def _ambiguous(state: WorkflowState) -> dict[str, object]:
        state["conversation"].current_intent = Intent.AMBIGUOUS
        return {
            "conversation": state["conversation"],
            "response": ChatResponse(message=AMBIGUOUS_MESSAGE, intent=Intent.AMBIGUOUS),
        }


def build_conversation_service(
    settings: Settings,
    leave_api_client: LeaveApiClient | None = None,
    store: SessionStore | None = None,
) -> ConversationService:
    local_extractor = LocalLeaveExtractor()
    if settings.llm_provider == "openai":
        extractor = FallbackLeaveExtractor(OpenAILeaveExtractor(settings), local_extractor)
    else:
        extractor = local_extractor
    if leave_api_client is not None:
        api_client = leave_api_client
    elif settings.demo_mode != "off":
        api_client = DemoLeaveApiClient(simulate_timeout=settings.demo_mode == "timeout")
    else:
        api_client = HttpLeaveApiClient(
            settings.leave_api_url,
            settings.request_timeout_seconds,
            api_key=settings.leave_api_key,
        )
    leave_agent = LeaveAgent(extractor, api_client, SystemClock(), settings.timezone)
    return ConversationService(
        build_intent_router(settings),
        build_policy_agent(settings),
        leave_agent,
        store or InMemorySessionStore(),
    )
