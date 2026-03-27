#!/usr/bin/env python3
"""
Neural Maximus Engine - CLI Interface
Interactive Chat with AI
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown

from neural_maximus.core.engine import NeuralMaximus

console = Console()

BANNER = """
╔═══════════════════════════════════════════════════════════════╗
║  ███╗   ███╗███████╗██╗  ██╗██╗   ██╗████████╗██╗   ██╗██████╗ ║
║  ████╗ ████║██╔════╝╚██╗██╔╝██║   ██║╚══██╔══╝██║   ██║██╔══██╗║
║  ██╔████╔██║█████╗   ╚███╔╝ ██║   ██║   ██║   ██║   ██║██████╔╝║
║  ██║╚██╔╝██║██╔══╝   ██╔██╗ ██║   ██║   ██║   ██║   ██║██╔══██╗║
║  ██║ ╚═╝ ██║███████╗██╔╝ ██╗╚██████╔╝   ██║   ╚██████╔╝██║  ██║║
║  ╚═╝     ╚═╝╚══════╝╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝ ╚═╝  ╚═╝║
║                     ENGINE - AI Locale Puissante              ║
╚═══════════════════════════════════════════════════════════════╝
"""

class NeuralCLI:
    """Neural Maximus CLI"""
    
    def __init__(self):
        self.engine = NeuralMaximus()
        self.history = []
        self.running = True
        
    def start(self):
        """Start CLI"""
        console.clear()
        console.print(BANNER, style="bold cyan")
        console.print("\n[bold]Mode:[/bold] ", end="")
        
        try:
            console.print("[yellow]Chargement...[/yellow]")
            self.engine.initialize()
            console.print(f"[green]{self.engine.mode.upper()}[/green]")
        except Exception as e:
            console.print(f"[red]Erreur: {e}[/red]")
            return
        
        console.print("\n[bold]Commandes:[/bold] /exit, /clear, /mode, /help")
        console.print("[bold]──────────────────────────────────────[/bold]\n")
        
        while self.running:
            try:
                self.process()
            except KeyboardInterrupt:
                console.print("\n[yellow]Au revoir![/yellow]")
                break
    
    def process(self):
        """Process input"""
        user = Prompt.ask("\n[bold cyan]Vous[/bold cyan]")
        
        if not user.strip():
            return
        
        if user.startswith('/'):
            self.command(user)
            return
        
        self.history.append({"role": "user", "content": user})
        
        console.print("\n[bold green]Neural[/bold green]: ", end="")
        
        try:
            response = self.engine.chat(self.history)
            console.print(response)
            self.history.append({"role": "assistant", "content": response})
        except Exception as e:
            console.print(f"[red]Erreur: {e}[/red]")
    
    def command(self, cmd: str):
        """Handle commands"""
        c = cmd.lower().strip()
        
        if c in ['/exit', '/quit', '/q']:
            console.print("[yellow]Au revoir![/yellow]")
            self.running = False
        elif c == '/clear':
            self.history = []
            console.print("[green]Historique efface.[/green]")
        elif c == '/mode':
            new = "cloud" if self.engine.mode == "local" else "local"
            self.engine.switch_mode(new)
            console.print(f"[green]Mode: {new.upper()}[/green]")
        elif c == '/help':
            console.print("""
[bold]Commandes:[/bold]
  /exit    - Quitter
  /clear   - Effacer historique
  /mode    - Changer mode (local/cloud)
  /help    - Aide
""")
        else:
            console.print(f"[yellow]Commande inconnue: {cmd}[/yellow]")

def main():
    cli = NeuralCLI()
    cli.start()

if __name__ == "__main__":
    main()
