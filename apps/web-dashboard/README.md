# Web Dashboard

The **Web Dashboard** is a modern Next.js application designed for administrators and users to interact with the AI Gateway.

## Tech Stack

```mermaid
block-beta
    columns 1
    block:Frontend
        NextJS(("Next.js"))
        React(("React"))
        Tailwind(("Tailwind CSS"))
    end
    block:Backend
        Node(("Node.js"))
        API(("Gateway API"))
    end
    Frontend --> Backend
```

## Features

- **Analytics**: Visualize token usage, cost, and latency over time.
- **User Management**: Create users, issue API keys, and set quotas.
- **Playground**: Test prompts against different models directly in the browser.

## Development

Currently in active development.

```bash
# Setup
pnpm install

# Run (Dev)
pnpm dev
# Opens at http://localhost:3000
```
