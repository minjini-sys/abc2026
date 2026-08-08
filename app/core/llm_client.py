"""LLM 공급자 추상화.

LLM_PROVIDER 환경변수로 openai/gemini 중 무엇을 쓸지 고른다. Gemini는 OpenAI 호환
엔드포인트(https://ai.google.dev/gemini-api/docs/openai)를 제공하므로 openai SDK를
그대로 재사용하고 base_url/api_key/기본 모델만 바꾼다.
"""
import os

PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()

_BASE_URLS = {
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
}
_API_KEY_ENV = {
    "openai": "OPENAI_API_KEY",
    "gemini": "GEMINI_API_KEY",
}
DEFAULT_MODEL = {
    "openai": "gpt-5-nano",
    "gemini": "gemini-3.6-flash",
}.get(PROVIDER, "gpt-5-nano")


def make_client(timeout: float):
    from openai import OpenAI

    api_key_env = _API_KEY_ENV.get(PROVIDER, "OPENAI_API_KEY")
    kwargs = {"api_key": os.environ[api_key_env], "timeout": timeout, "max_retries": 0}
    base_url = _BASE_URLS.get(PROVIDER)
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)
