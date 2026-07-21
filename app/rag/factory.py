from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.agents.policy_agent import LocalGroundedGenerator, PolicyAgent
from app.core.config import Settings
from app.models.policy import PolicyGeneration
from app.prompts.policy_prompt import POLICY_SYSTEM_PROMPT
from app.rag.embeddings import HashingEmbeddings
from app.rag.loader import MarkdownPolicyLoader
from app.rag.retriever import SimilarityPolicyRetriever
from app.rag.splitter import split_policy_documents
from app.rag.vector_store import InMemoryVectorStore


def build_policy_messages(question: str, contexts: list[str]) -> list[BaseMessage]:
    """Build the context-only policy prompt separately so grounding is testable."""
    prompt = ChatPromptTemplate.from_messages(
        [("system", POLICY_SYSTEM_PROMPT), ("human", "{question}")]
    )
    return prompt.format_messages(context="\n\n".join(contexts), question=question)


class OpenAIGroundedGenerator:
    def __init__(self, settings: Settings) -> None:
        model = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )
        self._model = model.with_structured_output(PolicyGeneration)

    async def generate(self, question: str, contexts: list[str]) -> PolicyGeneration:
        messages = build_policy_messages(question, contexts)
        response = await self._model.ainvoke(messages)
        return PolicyGeneration.model_validate(response)


def build_policy_agent(settings: Settings) -> PolicyAgent:
    loader = MarkdownPolicyLoader(settings.policy_path)
    documents = split_policy_documents(loader.load())

    if settings.llm_provider == "openai":
        embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            api_key=settings.openai_api_key,
        )
        generator = OpenAIGroundedGenerator(settings)
    else:
        embeddings = HashingEmbeddings()
        generator = LocalGroundedGenerator()

    store = InMemoryVectorStore(embeddings)
    store.add_documents(documents)
    return PolicyAgent(SimilarityPolicyRetriever(store), generator)
