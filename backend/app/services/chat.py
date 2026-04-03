from openai import OpenAI
import logging

from app.core import OPENAI_API_KEY, OPENAI_CHAT_MODEL

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)


def answer_with_context(question: str, context_chunks: list[str]) -> str:
    if not context_chunks:
        logger.warning("No context chunks provided for question")
        return "I don't know based on the selected document."

    context = "\n\n".join(context_chunks)
    if not context.strip():
        logger.warning("Context is empty after joining chunks")
        return "I don't know based on the selected document."

    system_prompt = (
        "You are a helpful assistant for question answering over uploaded documents. "
        "You can use the provided context to answer questions. "
        "If a question asks you to create something (like a study plan, summary, etc.) based on the document, "
        "use the information from the context to synthesize and create a thoughtful response. "
        "If the answer is truly not in the context at all, say you don't know. "
        "But try to be helpful and use the document information creatively when appropriate."
    )

    try:
        response = client.chat.completions.create(
            model=OPENAI_CHAT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Context from document:\n{context}\n\nQuestion: {question}",
                },
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        logger.error(f"Error in chat completion: {e}")
        return "I encountered an error while processing your request."
