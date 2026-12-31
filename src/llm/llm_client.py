import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel


def get_llm() -> BaseChatModel:
    """Build the configured chat model without sending a prompt."""
    load_dotenv()
    for key in ("LLM_PROVIDER", "LLM_MODEL", "LLM_API_KEY"):
        if not os.getenv(key, "").strip():
            raise ValueError(f"Set {key} in the environment or .env file.")

    return init_chat_model(
        model=os.environ["LLM_MODEL"],
        model_provider=os.environ["LLM_PROVIDER"],
        api_key=os.environ["LLM_API_KEY"],
    )
