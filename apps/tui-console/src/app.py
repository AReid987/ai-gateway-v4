from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Input, Button, Log, LoadingIndicator
import requests
import json
import asyncio

GATEWAY_URL = "http://localhost:4000"

class TuiApp(App):
    CSS = """
    Container {
        layout: grid;
        grid-size: 2;
        grid-columns: 1fr 3fr;
    }
    .box {
        height: 100%;
        border: solid green;
    }
    #sidebar {
        background: $boost;
    }
    #chat-log {
        height: 80%;
        border: solid blue;
        background: $surface;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        with Container():
            with Vertical(id="sidebar"):
                yield Static("🤖 Active Agents", classes="header")
                yield Static("• Hive Architect\n• Hive Worker\n• Exo Cluster", classes="box")
            with Vertical():
                yield Log(id="chat-log", highlight=True)
                with Horizontal():
                    yield Input(placeholder="Enter task...", id="input-box")
                    yield Button("Send", id="send-btn")
        yield Footer()

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "send-btn":
            await self.submit_task()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        await self.submit_task()

    async def submit_task(self):
        input_widget = self.query_one("#input-box", Input)
        log_widget = self.query_one("#chat-log", Log)
        task = input_widget.value

        if not task:
            return

        input_widget.value = ""
        log_widget.write(f"[User] {task}\n")

        # Call Gateway Logic (This calls the Orchestrator via FastAPI later)
        # For now we simulate the Orchestrator behavior until the Endpoint is ready to receive complex JSON
        # In real implementation: requests.post(f"{GATEWAY_URL}/v1/orchestrate", json={"task": task})

        log_widget.write(f"[System] Sending to Gateway...\n")

if __name__ == "__main__":
    app = TuiApp()
    app.run()
