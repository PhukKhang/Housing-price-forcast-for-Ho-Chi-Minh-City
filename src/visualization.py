import matplotlib.pyplot as plt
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