"""Agency example: where does prevention spending avert the most harm?

Ranks amount x channel cells by expected harm and best intervention,
under labeled scenario assumptions. Run:
    PYTHONPATH=src python examples/agency_targeting.py
"""

from beyond_victimization import targeting_grid

if __name__ == "__main__":
    grid = targeting_grid(p_scam=0.05, scam_type="investment")
    cols = [
        "amount", "channel", "expected_harm_base", "intervention",
        "expected_net_benefit", "break_even_p_scam",
    ]
    print(grid[cols].to_string(index=False))
    print(
        "\nScenario assumptions, not measured effects; see docs/methodology.md."
    )
