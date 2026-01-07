from langchain_community.vectorstores import FAISS
from langchain_community.embeddings.fake import FakeEmbeddings
from utils import get_persist_dir
import os

embeddings = FakeEmbeddings(size=384)

def build_or_load_faiss(chunks):
    persist_dir = get_persist_dir()
    index_file = os.path.join(persist_dir, "index.faiss")

    if os.path.exists(index_file):
        vectorstore = FAISS.load_local(
            persist_dir,
            embeddings,
            allow_dangerous_deserialization=True
        )
        vectorstore.add_documents(chunks)
    else:
        vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local(persist_dir)
    return vectorstore   # ✅ IMPORTANT


def retrieve_event_info(query: str) -> str:
    """Retrieve relevant event content for exact matching"""
    persist_dir = get_persist_dir()
    index_file = os.path.join(persist_dir, "index.faiss")

    if not os.path.exists(index_file):
        return "No documents indexed."

    vectorstore = FAISS.load_local(
        persist_dir,
        embeddings,
        allow_dangerous_deserialization=True
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 25})
    docs = retriever.invoke(query)

    return "\n".join(doc.page_content for doc in docs)
