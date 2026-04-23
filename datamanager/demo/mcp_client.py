import asyncio
from agents import Agent, Runner
from agents.mcp import MCPServerStdio

from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
import os
import logging
from agents import Agent, RunConfig, AsyncOpenAI, OpenAIChatCompletionsModel
from agents import Runner
from agents.mcp import MCPServerStdio
import asyncio

user_id = 2


logger = logging.getLogger(__name__)

external_client = AsyncOpenAI(
    api_key="AIzaSyCjso6k5ZdsIZqb8PDt2PUiMcqqxYtr_a4",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)

config = RunConfig(
    model=model,
    model_provider=external_client,
    tracing_disabled=True
)



async def main():
    # Connect to the custom MCP math server
    async with MCPServerStdio(
        params={
            "command": "python",
            "args": ["mcp_server.py"], 
        }
    ) as math_server:

        agent = Agent(
            name="DemoMCPAgent",
            instructions="You are a helpful math assistant. Use the available MCP tools to answer math questions.",
            mcp_servers=[math_server],
            model=model,
        )

        result = await Runner.run(agent, "What is 5 + 7?")
        print("Agent reply:", result.final_output)

if __name__ == "__main__":
    asyncio.run(main())