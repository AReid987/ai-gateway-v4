"""
Omni-Flow AI Gateway – Textual TUI
Intelligent routing with streaming chat display.
"""
from __future__ import annotations

import httpx
import asyncio
import json
import os
from typing import Any, Optional

from textual import work
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.reactive import reactive

from textual.widgets import (
    Footer,
    Header,
    Input,
    Static,
    RichLog,
)

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:4000")
CHAT_ENDPOINT = f"{GATEWAY_URL}/chat/completions"
HEALTH_ENDPOINT = f"{GATEWAY_URL}/health"
PROVIDERS_ENDPOINT = f"{GATEWAY_URL}/providers/status"


class StatusBar(Static):
    """Gateway health and provider status."""

    def __init__(self) -> None:
        super().__init__(markup=True)
        self.health: bool | None = None
        self.providers_active: int = 0

    def on_mount(self) -> None:
        self.update_health()
        self.set_interval(3, self.update_health)

    async def update_health(self) -> None:
        try:
            async with httpx.AsyncClient(timeout=2) as client:
                health_resp = await client.get(HEALTH_ENDPOINT)
                health_ok = health_resp.status_code == 200
                
                try:
                    prov_resp = await client.get(PROVIDERS_ENDPOINT)
                    if prov_resp.status_code == 200:
                        prov_data = prov_resp.json()
                        self.providers_active = prov_data.get("active", 0)
                except:
                    pass
        except Exception:
            health_ok = False

        if health_ok != self.health or True:
            self.health = health_ok
            status = "[bold green]● Gateway OK[/]" if health_ok else "[bold red]● Gateway Offline[/]"
            providers = f"[dim]({self.providers_active} providers)[/]" if self.providers_active > 0 else ""
            self.update(f"{status} {providers}")


class RoutingInfo(Static):
    """Shows which model was selected for the last request."""
    
    def __init__(self) -> None:
        super().__init__(markup=True)
        self.current_model: Optional[str] = None
        self.current_tier: Optional[str] = None
    
    def set_routing(self, model: str, tier: str) -> None:
        self.current_model = model
        self.current_tier = tier
        
        tier_icons = {
            "hive-architect": "🧠",
            "hive-worker": "⚡",
            "hive-swarm": "🚀",
            "hive-slm": "💻",
        }
        icon = tier_icons.get(tier, "🤖")
        
        self.update(f"[dim]{icon} {model}[/]")


class ChatMessage(Static):
    """A single chat message that can be updated for streaming."""
    
    content = reactive("")
    
    def __init__(self, role: str, initial_content: str = "", **kwargs) -> None:
        super().__init__(**kwargs)
        self.role = role
        self.content = initial_content
        self.styles.width = "100%"
        self.styles.height = "auto"
    
    def watch_content(self, content: str) -> None:
        """Update display when content changes."""
        if self.role == "user":
            self.update(f"[cyan]You:[/] {content}")
        else:
            self.update(f"[green]Assistant:[/] {content}")
    
    def append(self, text: str) -> None:
        """Append text to the message."""
        self.content += text


class ChatArea(ScrollableContainer):
    """Scrollable chat display area."""
    
    def __init__(self) -> None:
        super().__init__()
        self.styles.height = "1fr"
        self.styles.width = "100%"
        self.styles.border = ("solid", "#293038")
        self.styles.padding = (1, 2)
    
    def add_message(self, role: str, content: str = "") -> ChatMessage:
        """Add a new message to the chat."""
        message = ChatMessage(role, content)
        self.mount(message)
        self.scroll_end(animate=False)
        return message
    
    def clear_chat(self) -> None:
        """Clear all messages."""
        self.remove_children()


class Prompt(Input):
    """Command prompt that submits to the gateway."""

    def __init__(self) -> None:
        super().__init__(
            placeholder="Type your message and press Enter...",
            id="prompt",
        )

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if not event.value.strip():
            return
            
        self.disabled = True
        await self.app.send_to_gateway(event.value)
        self.value = ""
        self.disabled = False
        self.focus()


class OmniTUI(App[None]):
    """Main TUI application with intelligent routing."""

    CSS = """
    Screen { background: #111111; }
    Header { dock: top; }
    Footer { dock: bottom; }
    #top_bar { height: auto; padding: 0 1; }
    StatusBar { width: auto; padding: 0 2; }
    RoutingInfo { width: 1fr; content-align: right middle; padding: 0 2; }
    ChatArea { height: 1fr; margin: 1 2; }
    ChatMessage { width: 100%; height: auto; margin: 0 0 1 0; }
    Prompt { dock: bottom; margin: 0 2 1 2; }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+c", "clear_chat", "Clear chat"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Horizontal(
            Static("[bold]Omni-Flow AI Gateway[/]", classes="title"),
            RoutingInfo(),
            StatusBar(),
            id="top_bar"
        )
        yield ChatArea()
        yield Prompt()
        yield Footer()

    def on_mount(self) -> None:
        chat = self.query_one(ChatArea)
        chat.add_message("assistant", "Welcome! I'm ready to help. The intelligent router will select the best model for your task.")

    def action_clear_chat(self) -> None:
        self.query_one(ChatArea).clear_chat()

    async def send_to_gateway(self, user_msg: str) -> None:
        """Send message to gateway with streaming response."""
        chat = self.query_one(ChatArea)
        routing_info = self.query_one(RoutingInfo)
        
        # Add user message
        chat.add_message("user", user_msg)
        
        # Add placeholder for assistant response
        assistant_msg = chat.add_message("assistant", "")
        
        payload = {
            "model": "auto",
            "messages": [{"role": "user", "content": user_msg}],
            "stream": True,
            "temperature": 0.7,
            "fallback": True,
        }

        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream(
                    "POST", CHAT_ENDPOINT, json=payload, headers={"Content-Type": "application/json"}
                ) as resp:
                    if resp.status_code != 200:
                        error_text = await resp.aread()
                        assistant_msg.content = f"[red]Error: {error_text.decode()}[/]"
                        return
                    
                    async for raw in resp.aiter_text():
                        for line in raw.splitlines():
                            line = line.strip()
                            if line.startswith("data: "):
                                data = line[6:]
                                if data == "[DONE]":
                                    return
                                
                                try:
                                    chunk = json.loads(data)
                                    
                                    # Check for gateway routing info
                                    if "gateway_info" in chunk:
                                        info = chunk["gateway_info"]
                                        routing_info.set_routing(
                                            info.get("routed_to", "unknown"),
                                            info.get("tier", "unknown")
                                        )
                                    
                                    # Stream content
                                    if "choices" in chunk:
                                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                                        content = delta.get("content", "")
                                        if content:
                                            # Use call_from_thread to update UI from async context
                                            self.call_from_thread(assistant_msg.append, content)
                                            # Scroll to keep up with streaming
                                            chat.scroll_end(animate=False)
                                            
                                except json.JSONDecodeError:
                                    pass
                                except Exception as e:
                                    pass
                                    
        except httpx.ConnectError:
            assistant_msg.content = f"[red]Cannot connect to gateway at {GATEWAY_URL}[/]\n[dim]Start the gateway: cd apps/gateway && pdm run start[/]"
        except httpx.TimeoutException:
            assistant_msg.content = "[red]Request timed out[/]"
        except Exception as e:
            assistant_msg.content = f"[red]Error: {e}[/]"


if __name__ == "__main__":
    OmniTUI().run()
