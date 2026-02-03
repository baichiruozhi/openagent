"""CLI runner for GAIA agent."""

import argparse
import os

from gaia_agent.agent import GaiaAgent, ModelConfig, OpenAIClient


def run_cli() -> None:
    parser = argparse.ArgumentParser(description="Run the GAIA agent.")
    parser.add_argument("question", help="Question to answer.")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--base-url", default="https://api.openai.com/v1")
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", ""))
    args = parser.parse_args()

    config = ModelConfig(
        model=args.model,
        base_url=args.base_url,
        api_key=args.api_key,
    )
    client = OpenAIClient(config)
    agent = GaiaAgent(client)
    print(agent.ask(args.question))


if __name__ == "__main__":
    run_cli()
