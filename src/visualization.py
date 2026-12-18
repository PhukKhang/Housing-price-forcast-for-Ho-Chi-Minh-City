import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

from .config import COLOR_PALETTE, FIGURE_SIZE, FONT_FAMILY

sns.set_theme(style="whitegrid", palette=COLOR_PALETTE, font=FONT_FAMILY)


def histogram_kde(data, column="price_billion"):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.histplot(data=data, x=column, kde=True, ax=ax)
    ax.set(title="Phân bố giá bất động sản", xlabel="Giá (tỷ đồng)", ylabel="Số tin đăng")
    return fig, ax


def boxplot_by(data, x, y="price_billion", title=None):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.boxplot(data=data, x=x, y=y, ax=ax)
    ax.set(title=title or f"Phân bố giá theo {x}", xlabel=x, ylabel="Giá (tỷ đồng)")
    ax.tick_params(axis="x", rotation=35)
    return fig, ax


def scatter_price_area(data):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.scatterplot(data=data, x="area_m2", y="price_billion", hue="property_type", alpha=0.55, ax=ax)
    ax.set(title="Quan hệ giữa diện tích và giá", xlabel="Diện tích (m2)", ylabel="Giá (tỷ đồng)")
    return fig, ax


def correlation_heatmap(data):
    columns = [column for column in ["price_billion", "area_m2", "price_per_m2", "is_uytin", "is_vip"] if column in data]
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.heatmap(data[columns].corr(numeric_only=True), annot=True, fmt=".2f", cmap="vlag", ax=ax)
    ax.set(title="Tương quan giữa các biến số")
    return fig, ax


def listing_bar(data, column="property_type"):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    order = data[column].value_counts().index
    sns.countplot(data=data, y=column, order=order, ax=ax)
    ax.set(title="Số lượng tin theo loại hình", xlabel="Số tin đăng", ylabel=column)
    return fig, ax


def monthly_line(data):
    monthly = data.dropna(subset=["posted_at"]).assign(month=lambda frame: frame["posted_at"].dt.to_period("M").astype(str)).groupby("month").size().reset_index(name="listings")
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.lineplot(data=monthly, x="month", y="listings", marker="o", ax=ax)
    ax.set(title="Số tin đăng theo thời gian", xlabel="Tháng đăng", ylabel="Số tin đăng")
    ax.tick_params(axis="x", rotation=35)
    return fig, ax


def interactive_scatter_price_area(data, sample_size=2500, random_state=42):
    """Build an interactive Plotly scatter plot of area vs. price."""
    plot_data = data.sample(min(sample_size, len(data)), random_state=random_state)
    fig = px.scatter(
        plot_data,
        x="area_m2",
        y="price_billion",
        color="property_type",
        hover_data=["location", "price_text"],
        title="Tương tác: diện tích và giá",
    )
    fig.update_xaxes(title="Diện tích (m2)")
    fig.update_yaxes(title="Giá (tỷ đồng)")
    return fig


def interactive_supply_treemap(data, top_n_locations=20):
    """Build an interactive Plotly treemap by location, property_type, and price_segment."""
    treemap_data = data.copy()
    treemap_data["price_segment"] = pd.qcut(
        treemap_data["price_billion"],
        q=3,
        labels=["Thấp", "Trung bình", "Cao"],
        duplicates="drop",
    ).astype(str)
    treemap_data["location_group"] = treemap_data["location"].str.replace(
        ", TP. Hồ Chí Minh", "", regex=False
    )
    top_locations = treemap_data["location_group"].value_counts().head(top_n_locations).index
    treemap_data = treemap_data[treemap_data["location_group"].isin(top_locations)]
    treemap_data = (
        treemap_data.groupby(["location_group", "property_type", "price_segment"], observed=False)
        .size()
        .reset_index(name="listings")
    )
    treemap_data = treemap_data[treemap_data["listings"] > 0]
    return px.treemap(
        treemap_data,
        path=["location_group", "property_type", "price_segment"],
        values="listings",
        color="price_segment",
        title=f"Treemap nguồn cung: {top_n_locations} khu vực chính, loại hình và phân khúc giá",
    )