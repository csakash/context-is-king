"""LLM client wrapper for Google Gemini."""

from typing import Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from ..config import GOOGLE_API_KEY


def get_llm(
    model: str = "gemini-2.5-pro",
    temperature: float = 0.1,
    max_tokens: int = 8192,
) -> ChatGoogleGenerativeAI:
    """
    Get a configured LLM instance.
    
    Args:
        model: Model name to use
        temperature: Temperature for generation
        max_tokens: Maximum tokens in response
        
    Returns:
        Configured ChatGoogleGenerativeAI instance
    """
    if not GOOGLE_API_KEY:
        raise ValueError(
            "GOOGLE_API_KEY not found. Please set it in your .env file."
        )
    
    return ChatGoogleGenerativeAI(
        model=model,
        temperature=temperature,
        max_output_tokens=max_tokens,
        google_api_key=GOOGLE_API_KEY,
    )


async def analyze_with_llm(
    llm: ChatGoogleGenerativeAI,
    prompt: str,
    system_prompt: Optional[str] = None,
) -> str:
    """
    Send a prompt to the LLM and get a response.
    
    Args:
        llm: LLM instance
        prompt: User prompt
        system_prompt: Optional system prompt
        
    Returns:
        LLM response as string
    """
    messages = []
    
    if system_prompt:
        messages.append(SystemMessage(content=system_prompt))
    
    messages.append(HumanMessage(content=prompt))
    
    try:
        response = await llm.ainvoke(messages)
        return response.content
    except Exception as e:
        raise RuntimeError(f"LLM call failed: {str(e)}")


def analyze_with_llm_sync(
    llm: ChatGoogleGenerativeAI,
    prompt: str,
    system_prompt: Optional[str] = None,
) -> str:
    """
    Synchronous version of analyze_with_llm.
    
    Args:
        llm: LLM instance
        prompt: User prompt
        system_prompt: Optional system prompt
        
    Returns:
        LLM response as string
    """
    messages = []
    
    if system_prompt:
        messages.append(SystemMessage(content=system_prompt))
    
    messages.append(HumanMessage(content=prompt))
    
    try:
        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        raise RuntimeError(f"LLM call failed: {str(e)}")
