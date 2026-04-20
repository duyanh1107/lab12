"""
Mock LLM used by the complete lab project.
No real API key is required, so the exercises can focus on infra and deployment.
"""
import random
import time


MOCK_RESPONSES = {
    "default": [
        "Day 12 complete agent is running with a mock response.",
        "The service is healthy and able to answer requests in demo mode.",
        "This mock answer stands in for a real LLM call during infrastructure exercises.",
    ],
    "docker": [
        "Docker packages the app and its dependencies so the same image can run consistently across machines.",
    ],
    "deploy": [
        "Deployment moves the service from a local machine to infrastructure other people can access.",
    ],
    "health": [
        "Health checks help the platform know whether the service should keep receiving traffic.",
    ],
}


def ask(question: str, delay: float = 0.1) -> str:
    time.sleep(delay + random.uniform(0, 0.05))

    question_lower = question.lower()
    for keyword, responses in MOCK_RESPONSES.items():
        if keyword in question_lower:
            return random.choice(responses)

    return random.choice(MOCK_RESPONSES["default"])
