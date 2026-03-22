import requests

def analyze_code(code_patch):

    # define the system prompt and instructions
    prompt = f"""
You are an expert software engineer performing a code review.

Analyze the following code changes and suggest improvements,
possible bugs, performance issues, and style improvements.

Code Changes:
{code_patch}

Provide clear suggestions.
"""

    # send the prompt to our local Ollama instance running Mistral
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:1b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to reach Ollama at http://localhost:11434: {exc}") from exc

    result = response.json()
    if "response" not in result:
        raise RuntimeError("Unexpected response from Ollama: missing 'response' field")

    return result["response"]