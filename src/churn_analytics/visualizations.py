"""Publication-quality visualization generator for Credit Card Customer Churn."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from churn_analytics.config import VISUALIZATIONS_DIR
from churn_analytics.logging_utils import get_logger

logger = get_logger(__name__)

PALETTE = {
    "Existing Customer": "#1E5AA8",
    "Attrited Customer": "#D94848",
    "primary": "#1B365D",
    "secondary": "#2B6CB0",
    "accent": "#D97706",
    "muted": "#64748B",
}


def _configure_matplotlib() -> None:
    """Apply consistent high-resolution styling and disable $ math parsing."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({
        "text.parse_math": False,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.labelsize": 10.5,
        "axes.edgecolor": "#CBD5E1",
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
        "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
    })


def _save_fig(fig: plt.Figure, path: Path) -> None:
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_all_visualizations(
    enriched_df: pd.DataFrame,
    output_dir: Path = VISUALIZATIONS_DIR,
) -> list[Path]:
    """Generate and save all 14 analytical and EDA visualizations."""
    _configure_matplotlib()
    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []
    total = len(enriched_df)
    overall_churn_rate = enriched_df["Is_Churned"].mean() * 100

    # 1. Customer Churn Distribution
    fig, ax = plt.subplots(figsize=(7.5, 5))
    order = ["Existing Customer", "Attrited Customer"]
    counts = enriched_df["Attrition_Flag"].value_counts().reindex(order)
    bars = ax.bar(order, counts.values, color=[PALETTE[o] for o in order], width=0.55)
    for bar, val in zip(bars, counts.values):
        pct = val / total * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + total * 0.015,
            f"{val:,}\n({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(0, counts.max() * 1.18)
    ax.set_title("Customer Attrition Overview (n = 10,127)", pad=14)
    ax.set_ylabel("Number of Customers")
    ax.set_xlabel("Account Status")
    sns.despine(ax=ax)
    p = output_dir / "churn_distribution.png"
    _save_fig(fig, p)
    generated.append(p)

    # 2. Gender Distribution
    fig, ax = plt.subplots(figsize=(7, 5))
    g_counts = enriched_df["Gender"].value_counts()
    labels = ["Female (F)" if k == "F" else "Male (M)" for k in g_counts.index]
    bars = ax.bar(labels, g_counts.values, color=["#2B6CB0", "#4A5568"], width=0.5)
    for bar, val in zip(bars, g_counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + total * 0.012,
            f"{val:,} ({val / total * 100:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(0, g_counts.max() * 1.15)
    ax.set_title("Customer Portfolio by Gender", pad=12)
    ax.set_ylabel("Number of Customers")
    ax.set_xlabel("Gender")
    sns.despine(ax=ax)
    p = output_dir / "gender_distribution.png"
    _save_fig(fig, p)
    generated.append(p)

    # 3. Age Distribution by Churn Status
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.histplot(
        data=enriched_df,
        x="Customer_Age",
        hue="Attrition_Flag",
        hue_order=["Existing Customer", "Attrited Customer"],
        palette=PALETTE,
        bins=22,
        kde=True,
        alpha=0.45,
        ax=ax,
    )
    mean_age = enriched_df["Customer_Age"].mean()
    ax.axvline(mean_age, color="#0F172A", linestyle="--", linewidth=1.5, label=f"Mean Age: {mean_age:.1f} yrs")
    ax.set_title("Customer Age Distribution by Attrition Status", pad=12)
    ax.set_xlabel("Customer Age (Years)")
    ax.set_ylabel("Customer Count")
    ax.legend(title="Status")
    sns.despine(ax=ax)
    p = output_dir / "age_distribution.png"
    _save_fig(fig, p)
    generated.append(p)

    # 4. Income Category Distribution
    fig, ax = plt.subplots(figsize=(9, 5.2))
    inc_counts = enriched_df["Income_Category"].value_counts()
    bars = ax.barh(inc_counts.index[::-1], inc_counts.values[::-1], color=PALETTE["secondary"], height=0.62)
    for bar, val in zip(bars, inc_counts.values[::-1]):
        ax.text(
            val + 45,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,} ({val / total * 100:.1f}%)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_xlim(0, inc_counts.max() * 1.22)
    ax.set_title("Customer Distribution by Annual Income Category", pad=12)
    ax.set_xlabel("Number of Customers")
    ax.set_ylabel("Income Category")
    sns.despine(ax=ax)
    p = output_dir / "income_category.png"
    _save_fig(fig, p)
    generated.append(p)

    # 5. Card Category Distribution
    fig, ax = plt.subplots(figsize=(7.5, 5))
    c_counts = enriched_df["Card_Category"].value_counts()
    bars = ax.bar(c_counts.index, c_counts.values, color=["#1E5AA8", "#64748B", "#D97706", "#0F766E"], width=0.55)
    for bar, val in zip(bars, c_counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + total * 0.015,
            f"{val:,}\n({val / total * 100:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_ylim(0, c_counts.max() * 1.18)
    ax.set_title("Credit Card Portfolio Mix by Card Tier", pad=12)
    ax.set_xlabel("Card Category")
    ax.set_ylabel("Number of Customers")
    sns.despine(ax=ax)
    p = output_dir / "card_category.png"
    _save_fig(fig, p)
    generated.append(p)

    # 6. Credit Limit Distribution
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.histplot(enriched_df["Credit_Limit"], bins=32, kde=True, color=PALETTE["secondary"], ax=ax)
    mean_cl = enriched_df["Credit_Limit"].mean()
    med_cl = enriched_df["Credit_Limit"].median()
    ax.axvline(mean_cl, color="#D94848", linestyle="--", linewidth=1.6, label=f"Mean: ${mean_cl:,.0f}")
    ax.axvline(med_cl, color="#0F766E", linestyle="-.", linewidth=1.6, label=f"Median: ${med_cl:,.0f}")
    ax.set_title("Credit Limit Distribution (Right-Skewed Portfolio)", pad=12)
    ax.set_xlabel("Credit Limit (USD)")
    ax.set_ylabel("Customer Count")
    ax.legend()
    sns.despine(ax=ax)
    p = output_dir / "credit_limit_distribution.png"
    _save_fig(fig, p)
    generated.append(p)

    # 7. Transaction Amount Distribution by Churn Status
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    sns.histplot(
        data=enriched_df,
        x="Total_Trans_Amt",
        hue="Attrition_Flag",
        hue_order=["Existing Customer", "Attrited Customer"],
        palette=PALETTE,
        bins=35,
        kde=True,
        alpha=0.45,
        ax=ax,
    )
    active_mean = enriched_df.loc[enriched_df["Is_Churned"] == 0, "Total_Trans_Amt"].mean()
    churn_mean = enriched_df.loc[enriched_df["Is_Churned"] == 1, "Total_Trans_Amt"].mean()
    ax.axvline(active_mean, color=PALETTE["Existing Customer"], linestyle="--", linewidth=1.6, label=f"Active Mean: ${active_mean:,.0f}")
    ax.axvline(churn_mean, color=PALETTE["Attrited Customer"], linestyle="--", linewidth=1.6, label=f"Churned Mean: ${churn_mean:,.0f}")
    ax.set_title("12-Month Transaction Amount: Active vs Churned Customers", pad=12)
    ax.set_xlabel("Total Transaction Amount (USD)")
    ax.set_ylabel("Customer Count")
    ax.legend()
    sns.despine(ax=ax)
    p = output_dir / "transaction_amount_distribution.png"
    _save_fig(fig, p)
    generated.append(p)

    # 8. Correlation Heatmap
    fig, ax = plt.subplots(figsize=(13, 10))
    numeric_cols = [
        c for c in enriched_df.select_dtypes(include=["int64", "float64", "int32", "float32"]).columns
        if c not in {"CLIENTNUM", "Credit_Utilization_Pct"}
    ]
    corr = enriched_df[numeric_cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(
        corr,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        annot_kws={"size": 8.5},
        ax=ax,
    )
    ax.set_title("Feature Correlation Matrix (Numeric & Behavioral Metrics)", pad=14)
    p = output_dir / "correlation_heatmap.png"
    _save_fig(fig, p)
    generated.append(p)

    # 9. Credit Limit Boxplot by Card Category & Churn Status
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    sns.boxplot(
        data=enriched_df,
        x="Card_Category",
        y="Credit_Limit",
        hue="Attrition_Flag",
        order=["Blue", "Silver", "Gold", "Platinum"],
        hue_order=["Existing Customer", "Attrited Customer"],
        palette=PALETTE,
        ax=ax,
    )
    ax.set_title("Credit Limit Distribution by Card Tier and Attrition Status", pad=12)
    ax.set_xlabel("Card Category")
    ax.set_ylabel("Credit Limit (USD)")
    ax.legend(title="Account Status", loc="upper left")
    sns.despine(ax=ax)
    p = output_dir / "boxplot_credit_limit.png"
    _save_fig(fig, p)
    generated.append(p)

    # 10. Churn by Gender (Counts + Churn Rate %)
    fig, ax = plt.subplots(figsize=(8, 5.2))
    gender_tbl = pd.crosstab(enriched_df["Gender"], enriched_df["Attrition_Flag"])[
        ["Existing Customer", "Attrited Customer"]
    ]
    x = np.arange(len(gender_tbl.index))
    width = 0.35
    b1 = ax.bar(x - width / 2, gender_tbl["Existing Customer"], width, label="Existing Customer", color=PALETTE["Existing Customer"])
    b2 = ax.bar(x + width / 2, gender_tbl["Attrited Customer"], width, label="Attrited Customer", color=PALETTE["Attrited Customer"])
    for idx, gender in enumerate(gender_tbl.index):
        tot_g = gender_tbl.loc[gender].sum()
        churn_pct = gender_tbl.loc[gender, "Attrited Customer"] / tot_g * 100
        ax.text(x[idx] - width / 2, gender_tbl.loc[gender, "Existing Customer"] + 80, f"{gender_tbl.loc[gender, 'Existing Customer']:,}", ha="center", fontsize=9.5, fontweight="bold")
        ax.text(x[idx] + width / 2, gender_tbl.loc[gender, "Attrited Customer"] + 80, f"{gender_tbl.loc[gender, 'Attrited Customer']:,}\n({churn_pct:.1f}% churn)", ha="center", fontsize=9, fontweight="bold", color=PALETTE["Attrited Customer"])
    ax.set_xticks(x)
    ax.set_xticklabels(["Female (F)" if g == "F" else "Male (M)" for g in gender_tbl.index])
    ax.set_ylim(0, gender_tbl.values.max() * 1.2)
    ax.set_title("Customer Churn Volume & Rate by Gender", pad=12)
    ax.set_ylabel("Number of Customers")
    ax.legend()
    sns.despine(ax=ax)
    p = output_dir / "churn_by_gender.png"
    _save_fig(fig, p)
    generated.append(p)

    # 11. Churn Rate by Demographic & Card Segments (4-Panel Executive Chart)
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.5))
    panels = [
        ("Age_Group", "Churn Rate by Age Group", ["<=35", "36-45", "46-55", "56+"]),
        ("Income_Category", "Churn Rate by Income Category", None),
        ("Education_Level", "Churn Rate by Education Level", None),
        ("Card_Category", "Churn Rate by Card Category", ["Blue", "Silver", "Gold", "Platinum"]),
    ]
    for ax, (col, title, fixed_order) in zip(axes.flat, panels):
        seg = (
            enriched_df.groupby(col, observed=False)
            .agg(total=("CLIENTNUM", "count"), churn_rate=("Is_Churned", lambda s: s.mean() * 100))
            .reset_index()
        )
        if fixed_order:
            seg[col] = pd.Categorical(seg[col], categories=fixed_order, ordered=True)
            seg = seg.sort_values(col)
        else:
            seg = seg.sort_values("churn_rate", ascending=True)
        colors = ["#D94848" if r > overall_churn_rate else "#2B6CB0" for r in seg["churn_rate"]]
        bars = ax.barh(seg[col].astype(str), seg["churn_rate"], color=colors, height=0.6)
        ax.axvline(overall_churn_rate, color="#0F172A", linestyle="--", linewidth=1.3, label=f"Portfolio Avg ({overall_churn_rate:.2f}%)")
        for bar, rate, cnt in zip(bars, seg["churn_rate"], seg["total"]):
            ax.text(rate + 0.4, bar.get_y() + bar.get_height() / 2, f"{rate:.2f}% (n={cnt:,})", va="center", fontsize=8.8, fontweight="bold")
        ax.set_xlim(0, max(seg["churn_rate"].max() * 1.32, 25))
        ax.set_title(title, pad=10)
        ax.set_xlabel("Churn Rate (%)")
        ax.legend(loc="lower right", fontsize=8.5)
        sns.despine(ax=ax)
    fig.suptitle("Customer Churn Rate Comparison Across Key Segments", fontsize=15, fontweight="bold", y=1.01)
    fig.tight_layout()
    p = output_dir / "churn_rate_by_segments.png"
    _save_fig(fig, p)
    generated.append(p)

    # 12. Churn by Inactivity & Service Contacts
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    for ax, col, xlabel, title in [
        (ax1, "Months_Inactive_12_mon", "Inactive Months (Last 12 Months)", "Churn Rate by Months Inactive"),
        (ax2, "Contacts_Count_12_mon", "Customer Service Contacts (Last 12 Months)", "Churn Rate by Service Contacts"),
    ]:
        grp = (
            enriched_df.groupby(col)
            .agg(total=("CLIENTNUM", "count"), churn_rate=("Is_Churned", lambda s: s.mean() * 100))
            .reset_index()
        )
        bars = ax.bar(grp[col].astype(str), grp["churn_rate"], color=["#D94848" if r > overall_churn_rate else "#2B6CB0" for r in grp["churn_rate"]], width=0.58)
        ax.axhline(overall_churn_rate, color="#0F172A", linestyle="--", linewidth=1.3, label=f"Avg: {overall_churn_rate:.2f}%")
        for bar, rate, cnt in zip(bars, grp["churn_rate"], grp["total"]):
            ax.text(bar.get_x() + bar.get_width() / 2, rate + 1.5, f"{rate:.1f}%\n(n={cnt:,})", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
        ax.set_ylim(0, min(115, grp["churn_rate"].max() * 1.22))
        ax.set_title(title, pad=12)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Churn Rate (%)")
        ax.legend(loc="upper left")
        sns.despine(ax=ax)
    fig.suptitle("Early Warning Signals: Inactivity & Support Contact Escalation", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    p = output_dir / "churn_by_inactivity_and_contacts.png"
    _save_fig(fig, p)
    generated.append(p)

    # 13. Churn by Transaction Behavior
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.4))
    sns.scatterplot(
        data=enriched_df,
        x="Total_Trans_Ct",
        y="Total_Trans_Amt",
        hue="Attrition_Flag",
        hue_order=["Existing Customer", "Attrited Customer"],
        palette=PALETTE,
        alpha=0.45,
        s=22,
        ax=ax1,
    )
    ax1.set_title("Transaction Volume vs Spend by Status", pad=12)
    ax1.set_xlabel("Total Transaction Count (12 Months)")
    ax1.set_ylabel("Total Transaction Amount (USD)")
    ax1.legend(title="Status")
    sns.despine(ax=ax1)

    tier_order = ["Low (<=40)", "Moderate (41-65)", "High (66-90)", "Very High (91+)"]
    tf_grp = (
        enriched_df.groupby("Trans_Frequency_Tier")
        .agg(total=("CLIENTNUM", "count"), churn_rate=("Is_Churned", lambda s: s.mean() * 100))
        .reindex(tier_order)
        .reset_index()
    )
    bars = ax2.bar(tf_grp["Trans_Frequency_Tier"], tf_grp["churn_rate"], color=["#D94848" if r > overall_churn_rate else "#2E8B57" for r in tf_grp["churn_rate"]], width=0.55)
    ax2.axhline(overall_churn_rate, color="#0F172A", linestyle="--", linewidth=1.3, label=f"Avg: {overall_churn_rate:.2f}%")
    for bar, rate, cnt in zip(bars, tf_grp["churn_rate"], tf_grp["total"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, rate + 1.0, f"{rate:.2f}%\n(n={cnt:,})", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.set_ylim(0, tf_grp["churn_rate"].max() * 1.25)
    ax2.set_title("Churn Rate by Transaction Frequency Tier", pad=12)
    ax2.set_xlabel("Annual Transaction Frequency Tier")
    ax2.set_ylabel("Churn Rate (%)")
    ax2.tick_params(axis="x", rotation=12)
    ax2.legend()
    sns.despine(ax=ax2)

    fig.suptitle("Customer Engagement Impact on Attrition", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    p = output_dir / "churn_by_transaction_behavior.png"
    _save_fig(fig, p)
    generated.append(p)

    # 14. Churn by Credit Utilization Band
    fig, ax1 = plt.subplots(figsize=(9.5, 5.4))
    band_order = ["0-20%", "21-40%", "41-60%", "61-80%", "81-100%"]
    u_grp = (
        enriched_df.groupby("Utilization_Band")
        .agg(
            active=("Is_Churned", lambda s: int((s == 0).sum())),
            churned=("Is_Churned", "sum"),
            churn_rate=("Is_Churned", lambda s: s.mean() * 100),
        )
        .reindex(band_order)
        .reset_index()
    )
    x = np.arange(len(u_grp))
    ax1.bar(x, u_grp["active"], label="Active Customers", color=PALETTE["Existing Customer"], width=0.55)
    ax1.bar(x, u_grp["churned"], bottom=u_grp["active"], label="Churned Customers", color=PALETTE["Attrited Customer"], width=0.55)
    ax1.set_xticks(x)
    ax1.set_xticklabels(u_grp["Utilization_Band"])
    ax1.set_xlabel("Credit Utilization Ratio Band")
    ax1.set_ylabel("Number of Customers")
    ax1.set_ylim(0, (u_grp["active"] + u_grp["churned"]).max() * 1.18)

    ax2 = ax1.twinx()
    ax2.plot(x, u_grp["churn_rate"], color="#0F172A", marker="o", linewidth=2.2, label="Churn Rate (%)")
    for idx, rate in enumerate(u_grp["churn_rate"]):
        ax2.text(idx, rate + 1.2, f"{rate:.1f}%", ha="center", fontsize=9.5, fontweight="bold", color="#0F172A")
    ax2.set_ylabel("Churn Rate (%)")
    ax2.set_ylim(0, max(u_grp["churn_rate"].max() * 1.35, 30))
    ax2.grid(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
    ax1.set_title("Customer Volume & Churn Rate by Credit Utilization Band", pad=12)
    sns.despine(ax=ax1, right=False)
    p = output_dir / "churn_by_utilization_band.png"
    _save_fig(fig, p)
    generated.append(p)

    logger.info("Generated %d visualizations in %s", len(generated), output_dir)
    return generated
