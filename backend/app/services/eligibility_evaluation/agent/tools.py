from langchain_core.tools import tool


def make_consult_handbook(vector_store, hits: list[str]):
    """
    Build a `consult_handbook` tool bound to the given vector store. Every call
    appends the retrieved excerpts to `hits` so the calling node can merge them
    back into the graph state.
    """

    @tool
    def consult_handbook(query: str) -> str:
        """
        Consult the underwriting handbook for information related to the query.
        Use this to find rules or thresholds relevant to a client's life
        insurance eligibility.
        """
        docs = vector_store.similarity_search(query, k=3)
        chunks = [
            f"[Page {d.metadata.get('page', '?')}]\n{d.page_content}" for d in docs
        ]
        text = "\n\n".join(chunks)
        hits.append(text)
        return text

    return consult_handbook
