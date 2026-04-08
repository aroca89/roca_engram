"""
main.py — Punto de entrada de roca_engram.

Arranca el servidor de memoria persistente en localhost:7437.
"""
import click
import uvicorn
from rich.console import Console
from rich.panel import Panel

console = Console()

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 7437


@click.group()
def cli():
    """roca_engram — Servidor de memoria persistente para el ecosistema roca_AiHub."""
    pass


@cli.command()
@click.option("--host", default=DEFAULT_HOST, help="Host del servidor")
@click.option("--port", default=DEFAULT_PORT, help="Puerto del servidor")
@click.option("--reload", is_flag=True, help="Recarga automática (desarrollo)")
def start(host: str, port: int, reload: bool):
    """Arranca el servidor de memoria en localhost:7437."""
    console.print(Panel(
        f"[green]🧠 roca_engram iniciando...[/green]\n"
        f"Servidor: http://{host}:{port}\n"
        f"API docs: http://{host}:{port}/docs",
        title="roca_engram",
        border_style="green"
    ))
    uvicorn.run(
        "internal.api.server:app",
        host=host,
        port=port,
        reload=reload,
    )


@cli.command()
def status():
    """Muestra el estado del servidor de memoria."""
    import requests
    try:
        response = requests.get(f"http://{DEFAULT_HOST}:{DEFAULT_PORT}/health", timeout=2)
        if response.status_code == 200:
            console.print("[green]✅ roca_engram está en ejecución[/green]")
        else:
            console.print("[red]❌ roca_engram no responde correctamente[/red]")
    except requests.ConnectionError:
        console.print("[red]❌ roca_engram no está en ejecución[/red]")
        console.print("[dim]Usa 'roca-engram start' para iniciarlo[/dim]")


if __name__ == "__main__":
    cli()
