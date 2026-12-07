"""Short-lived optional ADK request runner; offline demo is the default."""

from __future__ import annotations

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent.agent import build_root_agent


async def ask_agent(prompt: str) -> str:
    service = InMemorySessionService()
    app_name = "synthetic_player_behavior_demo"
    user_id = "demo_user"
    agent = build_root_agent()
    runner = Runner(agent=agent, app_name=app_name, session_service=service)
    session = await service.create_session(app_name=app_name, user_id=user_id)
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    answers = []
    async for event in runner.run_async(user_id=user_id, session_id=session.id, new_message=message):
        if event.author == agent.name and event.content:
            answers.extend(part.text for part in event.content.parts if part.text)
    if not answers:
        raise RuntimeError("The optional agent returned no text.")
    return "\n\n".join(answers)
