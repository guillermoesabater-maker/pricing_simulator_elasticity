# -*- coding: utf-8 -*-
"""
Created on Mon Nov  3 17:26:06 2025

@author: Guille
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

CSV_PATH = r"C:/Users/Guille/Desktop/portfolio/simulator/final/retail_sales_dataset.csv"  

def log(m): 
    print(f"[INFO] {m}")


def normalize_cols(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    return df


def prepare_monthly(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega por categoría x mes para obtener base_price (media) y base_qty (suma)."""
    req = {"date", "product_category", "price_per_unit", "quantity"}
    if not req.issubset(df.columns):
        raise ValueError(f"Missing columns: {req - set(df.columns)}")
    df = df[(df["price_per_unit"] > 0) & (df["quantity"] > 0)].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["date"].dt.to_period("M")
    g = (
        df.groupby(["product_category", "month"], as_index=False)
          .agg(monthly_qty=("quantity", "sum"),
               monthly_price=("price_per_unit", "mean"))
    )
    g = g[g["monthly_qty"] > 0]
    return g


def simulate_curve(
    base_qty: float,
    base_price: float,
    elasticity: float,
    k_cost: float,
    n_sim: int = 5000,
    demand_sd: float = 0.08,
    cost_sd: float = 0.03,
    elast_sd: float = 0.10,
    guardrail_pct: float = 0.15,
    price_grid: int = 60,
    seed: int = 42
) -> pd.DataFrame:
    """Simula distribución de beneficio para un rango de precios alrededor del base."""
    rng = np.random.default_rng(seed)
    lo = base_price * (1 - guardrail_pct)
    hi = base_price * (1 + guardrail_pct)
    prices = np.linspace(lo, hi, price_grid)

    rows = []
    for p in prices:
        e_draw = rng.normal(elasticity, elast_sd, n_sim)
        d_shock = rng.normal(1.0, demand_sd, n_sim)
        c_shock = rng.normal(1.0, cost_sd, n_sim)

        q = base_qty * d_shock * (p / base_price) ** e_draw
        c = (k_cost * p) * c_shock
        profit = (p - c) * q

        rows.append({
            "price": p,
            "mean": float(np.mean(profit)),
            "std": float(np.std(profit, ddof=1)),
            "prob_loss": float(np.mean(profit < 0)),
            "p5": float(np.percentile(profit, 5)),
            # CVaR 5% (expected shortfall): media del 5% peor de la distribución
            "cvar": float(np.mean(np.sort(profit)[:max(1, int(0.05 * n_sim))]))
        })
    return pd.DataFrame(rows)


def select_optimum(sim_df: pd.DataFrame, objective: str = "mean", lam: float = 0.5) -> pd.Series:
    """Selecciona el precio óptimo según el objetivo."""
    if objective == "mean":
        idx = sim_df["mean"].idxmax()
        return sim_df.loc[idx]
    elif objective == "mean_risk_adj":
        sim_df = sim_df.copy()
        sim_df["score"] = sim_df["mean"] - lam * sim_df["std"]
        idx = sim_df["score"].idxmax()
        return sim_df.loc[idx]
    elif objective == "cvar":
        idx = sim_df["cvar"].idxmax()
        return sim_df.loc[idx]
    else:
        raise ValueError("Unknown objective (use: mean | mean_risk_adj | cvar)")


def plot_curve(sim_df: pd.DataFrame, category: str, objective: str, outdir: Path) -> Path:
    """Guarda la curva Expected Profit vs Price con banda +-1 std."""
    plt.figure(figsize=(7, 5))
    plt.plot(sim_df["price"], sim_df["mean"], label="Expected Profit")
    lower = sim_df["mean"] - sim_df["std"]
    upper = sim_df["mean"] + sim_df["std"]
    plt.fill_between(sim_df["price"], lower, upper, alpha=0.2, label="+-1 Std")
    if "score" in sim_df.columns:
        plt.plot(sim_df["price"], sim_df["score"], label="Mean - lambda*Std")
    plt.xlabel("Price")
    plt.ylabel("Profit")
    plt.title(f"{category} – Profit vs Price ({objective})")
    plt.legend()
    plt.tight_layout()
    p = outdir / f"profit_curve_{category}.png"
    plt.savefig(p, dpi=160)
    plt.close()
    return p


def sensitivity_table(
    base_qty: float,
    base_price: float,
    elasticity: float,
    k_cost: float,
    objective: str,
    lam: float,
    demand_sd: float,
    cost_sd: float,
    elast_sd: float,
    guardrail_pct: float,
    price_grid: int
) -> pd.DataFrame:
    """Tabla de sensibilidad para ε (±20%) y k (0.55, 0.60, 0.65)."""
    e_factors = [0.8, 1.0, 1.2]
    k_values = [0.55, 0.60, 0.65]
    rows = []
    for ef in e_factors:
        for k in k_values:
            sim_df = simulate_curve(
                base_qty, base_price, elasticity * ef, k,
                n_sim=2000, demand_sd=demand_sd, cost_sd=cost_sd, elast_sd=elast_sd,
                guardrail_pct=guardrail_pct, price_grid=price_grid, seed=123
            )
            opt = select_optimum(sim_df, objective, lam)
            rows.append({
                "e_factor": ef,
                "k_cost": k,
                "optimal_price": float(opt["price"]),
                "mean": float(opt["mean"]),
                "std": float(opt["std"]),
                "prob_loss": float(opt["prob_loss"]),
                "cvar": float(opt["cvar"])
            })
    return pd.DataFrame(rows)


def main():
    # ---------------------------------------------
    # 2) OPCIÓN B: PASAR CSV POR TERMINAL (si CSV_PATH está vacío)
    # ---------------------------------------------
    parser = argparse.ArgumentParser(description="Price Optimization under Uncertainty")
    parser.add_argument("--csv", type=str, default="retail_sales_dataset.csv",
                        help="Ruta al CSV si no usas CSV_PATH fijo arriba")
    parser.add_argument("--outdir", type=str, default="pricing_outputs_final",
                        help="Carpeta de salida")
    parser.add_argument("--objective", type=str, default="mean",
                        choices=["mean", "mean_risk_adj", "cvar"],
                        help="Objetivo de optimización")
    parser.add_argument("--lambda_std", type=float, default=0.5,
                        help="Lambda para mean_risk_adj (penaliza la std)")
    parser.add_argument("--k_cost", type=float, default=0.60,
                        help="Cost share k en c(p)=k*p")
    parser.add_argument("--demand_sd", type=float, default=0.08,
                        help="Volatilidad de demanda")
    parser.add_argument("--cost_sd", type=float, default=0.03,
                        help="Volatilidad de coste")
    parser.add_argument("--elasticity_sd", type=float, default=0.10,
                        help="Incertidumbre de elasticidad")
    parser.add_argument("--price_grid", type=int, default=60,
                        help="Número de puntos en el grid de precios")
    parser.add_argument("--guardrail_pct", type=float, default=0.15,
                        help="Rango permitido vs base (±)")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Resolver la ruta final del CSV: prioriza CSV_PATH si está relleno
    csv_to_load = CSV_PATH if CSV_PATH else args.csv
    log(f"Loading CSV -> {csv_to_load}")
    df = pd.read_csv(csv_to_load)
    df = normalize_cols(df)

    # Base mensual
    monthly = prepare_monthly(df)
    monthly.to_csv(outdir / "monthly_base.csv", index=False)
    log(f"Monthly base rows: {len(monthly)}")

    # Elasticidades por categoría (edita libremente)
    e_map = {"Beauty": -1.2, "Clothing": -1.0, "Electronics": -0.6}

    summary = []
    for cat, g in monthly.groupby("product_category"):
        if cat not in e_map:
            log(f"Skip {cat}: no elasticity provided")
            continue

        e = float(e_map[cat])
        base_price = float(g["monthly_price"].median())
        base_qty = float(g["monthly_qty"].median())
        if base_price <= 0 or base_qty <= 0:
            log(f"Skip {cat}: nonpositive base values")
            continue

        log(f"Sim {cat}: e={e:.3f}, base_price={base_price:.2f}, base_qty={base_qty:.2f}")
        sim_df = simulate_curve(
            base_qty, base_price, e, args.k_cost,
            n_sim=5000, demand_sd=args.demand_sd, cost_sd=args.cost_sd,
            elast_sd=args.elasticity_sd, guardrail_pct=args.guardrail_pct,
            price_grid=args.price_grid
        )
        sim_df.to_csv(outdir / f"simulation_{cat}.csv", index=False)
        opt = select_optimum(sim_df, args.objective, args.lambda_std)
        plot_curve(sim_df, cat, args.objective, outdir)

        sens = sensitivity_table(
            base_qty, base_price, e, args.k_cost, args.objective, args.lambda_std,
            args.demand_sd, args.cost_sd, args.elasticity_sd, args.guardrail_pct, args.price_grid
        )
        sens.to_csv(outdir / f"sensitivity_{cat}.csv", index=False)

        summary.append({
            "category": cat,
            "objective": args.objective,
            "elasticity": e,
            "base_price": base_price,
            "base_qty": base_qty,
            "optimal_price": float(opt["price"]),
            "expected_profit": float(opt["mean"]),
            "std_profit": float(opt["std"]),
            "prob_loss": float(opt["prob_loss"]),
            "cvar": float(opt["cvar"])
        })
        log(f"{cat}: Opt={opt['price']:.2f} | Mean={opt['mean']:.2f} | ProbLoss={opt['prob_loss']:.2%} | CVaR={opt['cvar']:.2f}")

    pd.DataFrame(summary).to_csv(outdir / "optimal_prices_summary.csv", index=False)
    log(f"Saved summary -> {outdir / 'optimal_prices_summary.csv'}")


if __name__ == "__main__":
    main()
