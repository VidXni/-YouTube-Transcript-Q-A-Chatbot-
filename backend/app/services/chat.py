from langchain_openai import ChatOpenAI
from app.services.vector_store import retrieve_similar_chunks

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.2
)


def normalize_video_id(video_id_or_url: str) -> str:
    if not video_id_or_url:
        return ""

    if "youtube.com" in video_id_or_url and "watch?v=" in video_id_or_url:
        return video_id_or_url.split("watch?v=")[-1].split("&")[0]

    if "youtu.be" in video_id_or_url:
        return video_id_or_url.split("youtu.be/")[-1].split("?")[0]

    return video_id_or_url

def chat_with_video(user_query: str, video_id: str):
    docs = retrieve_similar_chunks(
        query=user_query,
        k=4,
        filters={"video_id": video_id}
    )

    if not docs:
        return "I couldn't find relevant information in the video."

    context = "\n\n".join(doc.page_content for doc in docs)

    prompt = f"""
        You are a helpful assistant that should give asnwers as explaining facts on a youtube video transcript.
        Answer mainly using the context below which retrived via a youtube video transcript and also be nice and human like such as greeting(initially) and being humble.
        If the answer is not present, say you don't know.

        Context:
        {context}

        Question:
        {user_query}
        """

    response = llm.invoke(prompt)
    return response.content

