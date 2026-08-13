"""
Small abstraction for calling an LLM provider. Fill in your provider specific code (OpenAI, Anthropic/Claude, etc.)
This file provides a function `call_llm(prompt, model, max_tokens)` which you should implement for your chosen LLM.
"""

from typing import Dict, Any

def call_llm(prompt: str, model: str = "gpt-4o-mini", max_tokens: int = 1500) -> Dict[str, Any]:
    """
    Replace this body with your provider's SDK call.
    Example: for OpenAI, use openai.ChatCompletion.create(...).
    For Claude, call the Anthropic/Claude API with the prompt.
    Return a dict with keys: { "text": "<assistant output>", "raw": <provider raw response> }
    """
    raise NotImplementedError("Wire your LLM provider here (OpenAI/Anthropic).")
