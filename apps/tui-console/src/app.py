#!/usr/bin/env python3
"""
Omni-Flow Gateway – Operator TUI
pnpm tui
"""
from __future__ import annotations

import asyncio
import json
import os
from typing import Any
from datetime import datetime

import httpx
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, Grid
from textual.reactive import reactive
from textual.widgets import (
    Footer,
    Header,
    Input,
    Label,
    LoadingIndicator,
    RichLog,
    Static,
    TabbedContent,
    TabPane,
    TextArea,
    DataTable,
)
from textual.css.query import NoMatches

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:4000")
CHAT_EP = f"{GATEWAY_URL}/chat/completions"
HEALTH_EP = f"{GATEWAY_URL}/health"
ADMIN_EP = f"{GATEWAY_URL}/admin"
METRICS_EP = f"{GATEWAY_URL}/metrics"


class ConnectionStatus(Static):
    """Server connection indicator with pulse animation."""
    
    connected = reactive(False)
    
    def __init__(self) -> None:
        super().__init__(markup=True)
        
    def on_mount(self) -> None:
        self.update_status()
        self.set_interval(2, self.update_status)
    
    async def update_status(self) -> None:
        try:
            async with httpx.AsyncClient(timeout=2) as client:
                r = await client.get(HEALTH_EP)
                self.connected = r.status_code == 200
        except:
            self.connected = False
    
    def watch_connected(self, connected: bool) -> None:
        if connected:
            self.update("[bold green]●[/] Server Online")
            self.styles.color = "#00ff00"
        else:
            self.update("[bold red]●[/] Server Offline")
            self.styles.color = "#ff0000"


class ProviderStatusTable(DataTable):
    """Provider status with live updates."""
    
    def on_mount(self) -> None:
        self.add_columns("Provider", "Status", "Key")
        self.update_table()
        self.set_interval(5, self.update_table)
    
    async def update_table(self) -> None:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(f"{GATEWAY_URL}/providers/status")
                data = r.json()
            
            self.clear()
            for name, configured in data.get("configured", {}).items():
                status = "[green]●[/] active" if configured else "[red]●[/] missing"
                key = "✓" if configured else "✗"
                self.add_row(name, status, key)
        except Exception as e:
            self.clear()
            self.add_row("Error", str(e)[:20], "—")


class AnimatedLoading(Static):
    """Animated loading indicator with text."""
    
    def __init__(self, text: str = "Loading...") -> None:
        super().__init__(markup=True)
        self.loading_text = text
        self.frame = 0
        self.frames = ["◐", "◓", "◑", "◒"]
        
    def on_mount(self) -> None:
        self.set_interval(0.1, self.animate)
    
    def animate(self) -> None:
        self.frame = (self.frame + 1) % len(self.frames)
        self.update(f"{self.frames[self.frame]} {self.loading_text}")
    
    def stop(self) -> None:
        self.styles.display = "none"


class ChatMessage(Static):
    """Individual chat message."""
    
    def __init__(self, role: str, content: str = "", **kwargs) -> None:
        super().__init__(**kwargs)
        self.role = role
        self.message_content = content
        self.styles.width = "100%"
        self.styles.height = "auto"
        self.update_display()
    
    def update_display(self) -> None:
        if self.role == "user":
            self.update(f"[cyan]You:[/] {self.message_content}")
        elif self.role == "thinking":
            self.update(f"[dim]💭 Thinking...[/] {self.message_content}")
        else:
            self.update(f"[green]Assistant:[/] {self.message_content}")
    
    def append(self, text: str) -> None:
        self.message_content += text
        self.update_display()


class ChatArea(Vertical):
    """Chat area with thinking/response separation."""
    
    def __init__(self) -> None:
        super().__init__()
        self.messages = []
        self.current_response = None
        self.thinking_message = None
        
    def on_mount(self) -> None:
        self.styles.height = "1fr"
        self.styles.border = ("solid", "#293038")
        self.styles.padding = (1, 2)
    
    def add_user_message(self, text: str) -> None:
        msg = ChatMessage("user", text)
        self.mount(msg)
        self.messages.append(msg)
        self.scroll_end()
    
    def start_thinking(self) -> ChatMessage:
        """Show thinking indicator."""
        self.thinking_message = ChatMessage("thinking", "")
        self.mount(self.thinking_message)
        self.messages.append(self.thinking_message)
        self.scroll_end()
        return self.thinking_message
    
    def start_response(self) -> ChatMessage:
        """Start assistant response."""
        # Remove thinking message
        if self.thinking_message:
            self.thinking_message.remove()
            self.messages.remove(self.thinking_message)
            self.thinking_message = None
        
        self.current_response = ChatMessage("assistant", "")
        self.mount(self.current_response)
        self.messages.append(self.current_response)
        self.scroll_end()
        return self.current_response
    
    def append_to_response(self, text: str) -> None:
        if self.current_response:
            self.current_response.append(text)
            self.scroll_end()
    
    def finish_response(self) -> None:
        self.current_response = None
        self.scroll_end()
    
    def add_system_message(self, text: str) -> None:
        msg = Static(f"[dim]{text}[/]")
        msg.styles.width = "100%"
        self.mount(msg)
        self.scroll_end()
    
    def clear_chat(self) -> None:
        for msg in self.messages:
            msg.remove()
        self.messages = []
        self.current_response = None
        self.thinking_message = None


class RequestLog(RichLog):
    """Live request log."""
    
    def on_mount(self) -> None:
        self.border_title = "Request Log"
        self.styles.height = "1fr"
        self.write("[dim]Request logging started...[/]")
    
    def log_request(self, method: str, path: str, status: int, latency_ms: float = 0) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        color = "green" if status < 400 else "red"
        self.write(f"[dim]{ts}[/] [{color}]{status}[/] {method} {path} [{latency_ms:.0f}ms]")


class OmniTUIOperator(App[None]):
    """Operator dashboard for the AI gateway."""

    CSS = """
    Screen { background: #0d1117; }
    Header { dock: top; }
    Footer { dock: bottom; }
    
    /* Status bar at top */
    #status_bar { dock: top; height: auto; padding: 0 2; background: #161b22; }
    ConnectionStatus { width: auto; padding: 0 2; }
    
    /* Main layout */
    TabbedContent { height: 1fr; }
    
    /* Provider table */
    ProviderStatusTable { height: 1fr; }
    ProviderStatusTable > .datatable--header { background: #21262d; }
    
    /* Chat area */
    ChatArea { height: 1fr; overflow-y: auto; }
    ChatMessage { margin: 1 0; padding: 0 1; }
    
    /* Input area */
    #input_container { dock: bottom; height: auto; padding: 1 2; background: #161b22; }
    Input { width: 1fr; }
    AnimatedLoading { width: auto; padding: 0 2; }
    
    /* Logs */
    RequestLog { height: 1fr; }
    
    /* Config editor */
    TextArea { height: 1fr; }
    
    /* Loading indicator */
    LoadingIndicator { color: #58a6ff; }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+c", "clear_chat", "Clear chat"),
        ("ctrl+l", "focus_log", "Focus log"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        
        # Status bar
        with Horizontal(id="status_bar"):
            yield ConnectionStatus()
            yield Static("[dim]Omni-Flow AI Gateway[/]", id="title")
        
        # Main tabs
        with TabbedContent():
            with TabPane("Chat 💬", id="chat"):
                yield ChatArea()
                with Horizontal(id="input_container"):
                    yield AnimatedLoading("Routing...")
                    yield Input(placeholder="Type message and press Enter...", id="chat_input")
            
            with TabPane("Providers 🔌", id="providers"):
                yield ProviderStatusTable()
            
            with TabPane("Logs 📋", id="logs"):
                yield RequestLog()
            
            with TabPane("Config ⚙️", id="config"):
                yield TextArea(
                    text="// Gateway configuration\n// Edit and save (Ctrl+S in future)",
                    language="json",
                    show_line_numbers=True
                )
        
        yield Footer()

    def on_mount(self) -> None:
        # Hide loading indicator initially
        try:
            self.query_one(AnimatedLoading).styles.display = "none"
        except NoMatches:
            pass
        
        # Focus input
        try:
            self.query_one("#chat_input", Input).focus()
        except NoMatches:
            pass
    
    # -------------------------- actions ------------------------------------ #
    def action_clear_chat(self) -> None:
        try:
            self.query_one(ChatArea).clear_chat()
        except NoMatches:
            pass
    
    def action_focus_log(self) -> None:
        try:
            self.query_one(RequestLog).focus()
        except NoMatches:
            pass
    
    # -------------------------- chat input --------------------------------- #
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "chat_input":
            return
        if not event.value.strip():
            return
        
        # Get widgets
        chat = self.query_one(ChatArea)
        loading = self.query_one(AnimatedLoading)
        log = self.query_one(RequestLog)
        
        # Show loading
        loading.styles.display = "block"
        event.input.disabled = True
        
        # Add user message
        chat.add_user_message(event.value)
        
        # Start thinking indicator
        thinking = chat.start_thinking()
        
        # Send request
        start_time = asyncio.get_event_loop().time()
        
        payload = {
            "model": "auto",
            "messages": [{"role": "user", "content": event.value}],
            "stream": True,
            "temperature": 0.7,
        }
        
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream("POST", CHAT_EP, json=payload) as r:
                    latency = (asyncio.get_event_loop().time() - start_time) * 1000
                    log.log_request("POST", "/chat/completions", r.status_code, latency)
                    
                    if r.status_code != 200:
                        error = await r.aread()
                        chat.add_system_message(f"[red]Error: {error.decode()}[/]")
                        return
                    
                    # Start response (removes thinking)
                    response_msg = chat.start_response()
                    
                    # Stream response
                    async for raw in r.aiter_text():
                        for line in raw.splitlines():
                            if line.startswith("data: "):
                                data = line[6:]
                                if data == "[DONE]":
                                    chat.finish_response()
                                    break
                                
                                try:
                                    chunk = json.loads(data)
                                    
                                    # Handle gateway info (routing decisions)
                                    if "gateway_info" in chunk:
                                        info = chunk["gateway_info"]
                                        model = info.get("routed_to", "unknown")
                                        tier = info.get("tier", "unknown")
                                        loading.loading_text = f"Using {model} ({tier})"
                                    
                                    # Handle content
                                    if "choices" in chunk:
                                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                                        content = delta.get("content", "")
                                        if content:
                                            response_msg.append(content)
                                            
                                except json.JSONDecodeError:
                                    pass
                                except Exception as e:
                                    pass
                                    
        except httpx.ConnectError:
            chat.add_system_message(f"[red]Cannot connect to gateway at {GATEWAY_URL}[/]")
            chat.add_system_message("[dim]Start with: cd apps/gateway && pdm run start[/]")
        except Exception as e:
            chat.add_system_message(f"[red]Error: {e}[/]")
        finally:
            # Hide loading
            loading.styles.display = "none"
            event.input.disabled = False
            event.input.value = ""
            event.input.focus()


if __name__ == "__main__":
    OmniTUIOperator().run()
