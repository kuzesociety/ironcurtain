import typer
from rich.console import Console
from rich.table import Table
from typing import Optional
from pathlib import Path
import pandas as pd

from src.data.loader import load_player_data
from src.core.engine import get_transition_data, calculate_tier
from src.core.kernel import apply_contextual_kernel
from src.core.verifier import verify_data_integrity

app = typer.Typer()
console = Console()

@app.command()
def audit(
    player_name: str,
    recent_points: int,
    file_path: str,
    market_line: float = typer.Option(..., help="Current market line for the player"),
    pace: float = typer.Option(100.0, help="Projected pace for the upcoming game"),
    three_p: float = typer.Option(12.0, help="Projected 3P made for the opponent/matchup"),
    expected_games: int = typer.Option(0, help="Expected total games for verification (0 to skip)")
):
    """
    Performs a Deep-History Audit on a player using the Iron-Curtain protocol.
    """
    console.print(f"[bold blue]Initiating Iron-Curtain Audit for {player_name}...[/bold blue]")
    
    # 1. Verification Phase
    try:
        df = load_player_data(file_path)
        if expected_games > 0:
            verify_data_integrity(df, expected_games)
            console.print("[green][OK] Data Verification Passed[/green]")
    except Exception as e:
        console.print(f"[bold red][X] Data Error: {e}[/bold red]")
        raise typer.Exit(code=1)

    # 2. Transition Phase
    console.print(f"Analyzing transitions from [bold]{recent_points} PTS[/bold]...")
    next_game_scores = get_transition_data(df, recent_points)
    
    if not next_game_scores:
        console.print("[yellow][!] No historical matches found for this scoring output.[/yellow]")
        raise typer.Exit(code=0)
        
    sample_size = len(next_game_scores)
    console.print(f"Found [bold]{sample_size}[/bold] historical matches.")
    
    # 3. Contextual Kernel Phase
    # For MVP, we will simulate historical contexts since simple CSVs might not have Pace/Opp3P
    # We will assume a 'neutral' context for historical games if columns are missing
    
    next_game_contexts = []
    
    upcoming_context = {"pace": pace, "3p": three_p}
    
    # Calculate Context Median
    context_median = apply_contextual_kernel(next_game_scores, next_game_contexts, upcoming_context)
    
    # 4. Edge Calculation & Tiers
    edge = context_median - market_line
    tier = calculate_tier(abs(edge), sample_size)
    
    # Display Results
    table = Table(title=f"Iron-Curtain Audit: {player_name}")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")
    
    table.add_row("Recent Output", f"{recent_points} PTS")
    table.add_row("Market Line", str(market_line))
    table.add_row("Context Median", f"{context_median:.2f}")
    table.add_row("Edge", f"{edge:.2f}")
    table.add_row("Effective Sample (n)", str(sample_size))
    table.add_row("Tier", f"[bold]{tier}[/bold]")
    
    console.print(table)
    
    # Risk Profile
    if tier == "B" or tier == "Unranked":
        console.print("[red][!] HIGH RISK / LOW VARIANCE PROFILE[/red]")
    elif tier == "S":
        console.print("[green][OK] IRON-CLAD PLAY (Tier S)[/green]")

if __name__ == "__main__":
    app()
