# Creator Agent Demo for OptimAI Router

A public-safe prototype of an AI agent that helps Web3 creators research campaigns, structure content, plan media, and run a fact-check checklist before publishing.

## What it does

- Turns a campaign topic, creator goal, and verified fact into a structured brief.
- Produces a hook, content plan, media direction, and publishing checklist.
- Keeps a human creator in control: nothing is posted automatically.

## OptimAI Router integration plan

The production version will use OptimAI Router's OpenAI-compatible API to call open models for research summarisation, drafting, and media planning. API keys will stay server-side and will never be committed to this repository.

## Test OptimAI Router with one request

`test_router.py` sends one small chat-completions request to OptimAI Router. The API key is read only from the `ROUTER_API_KEY` environment variable; it is never printed, logged, or written to a file.

1. Create an API key in OptimAI Router and enable paid access for it with a low credit limit. The key is shown only once, so store it somewhere safe and never paste it into chat or commit it.
2. Run a dry run first, then one real request:

```bash
export ROUTER_BASE_URL="https://api-router.optimai.network/v1"
read -s ROUTER_API_KEY; export ROUTER_API_KEY; echo
python3 test_router.py --dry-run
python3 test_router.py
```

By default the script uses model `gemma3:1b`, at most 64 output tokens, and a charge cap of `1.000000` credits for the test request. Each request carries its own UUID `Idempotency-Key`, per the Router documentation.

Note: providers can access request content, so only use non-sensitive prompts when testing.

Official docs: https://router.optimai.network/docs/quickstart/

## Run locally

Open `index.html` in a browser. No build step or API key is required for this prototype.

## Safety

This demo contains no secrets, private account data, wallet information, or automated posting.
