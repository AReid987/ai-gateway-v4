# TUI Console

The **TUI Console** provides a developer-centric interface for the AI Gateway, running directly in your terminal. It connects to the gateway via messaging or direct API calls to visualize system state.

## Architecture

![TUI Architecture](../../docs/assets/tui-arch.png)

## Features

- **Dashboard View**: High-level system health loop.
- **Request Log**: Real-time stream of incoming requests and costs.
- **Config Editor**: Hot-reload configurations (e.g., enable/disable models).
- **Interactive**: Fully keyboard navigable.

## Quickstart

Run directly from the root workspace or this directory:

```bash
# From workspace root
pnpm dev --filter tui-console

# OR direct from directory
cd apps/tui-console
pdm run start
```
