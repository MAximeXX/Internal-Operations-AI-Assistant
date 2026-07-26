from pathlib import Path

from langchain_core.documents import Document


class MarkdownPolicyLoader:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[Document]:
        text = self.path.read_text(encoding="utf-8")
        documents: list[Document] = []
        section = "HR Policy"
        content: list[str] = []

        def append_section() -> None:
            body = " ".join(line.strip() for line in content if line.strip())
            if body:
                documents.append(
                    Document(
                        page_content=body,
                        metadata={"source": self.path.as_posix(), "section": section},
                    )
                )

        for line in text.splitlines():
            if line.startswith("## "):
                append_section()
                content.clear()
                section = line.removeprefix("## ").strip()
            elif not line.startswith("# "):
                content.append(line)
        append_section()
        return documents
