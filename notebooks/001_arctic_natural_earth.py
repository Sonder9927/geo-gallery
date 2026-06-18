import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Reproducing an Arctic Basemap from *Nature Geoscience*

    This notebook reproduces the Arctic orthographic basemap used in:

    > Tian, S., Li, D., Zhang, T. et al. (2026).
    > *Increasing river sediment concentration and flux across the pan-Arctic*.
    > Nature Geoscience, 19, 565–572.
    > https://doi.org/10.1038/s41561-026-01960-z

    The visualization was inspired by a reproduction tutorial published by **pygis** on WeChat.

    Rather than reproducing the entire scientific figure, this notebook focuses on the cartographic foundation of the map:
    the Arctic orthographic projection combined with the Natural Earth II raster basemap.

    The resulting workflow can be reused for many Earth science applications, including:

    - Arctic climate studies
    - Permafrost mapping
    - Wildfire visualization
    - Cryosphere research
    - Oceanographic and geophysical datasets
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Figure Analysis

    The original figure contains several components:

    1. A polar orthographic projection centered on the Arctic.
    2. A visually clean and publication-quality basemap.
    3. Additional thematic layers representing:
       - Retrogressive thaw slumps (RTSs)
       - Wildfire frequency
       - River sediment transport indicators
    4. Geographic annotations and gridlines.

    The most distinctive visual element is the background map.

    Unlike satellite imagery, the authors use a generalized cartographic raster that preserves geographic context while avoiding excessive visual complexity.

    This design choice is particularly effective when multiple scientific layers must be displayed simultaneously.

    ## Data Source

    The basemap is derived from the Natural Earth II raster dataset.

    Natural Earth II is not a true satellite image. Instead, it is a cartographically designed global raster that represents an idealized natural landscape with subdued colors and simplified land cover patterns.

    Typical visual characteristics include:

    - Soft green vegetation
    - Light brown arid regions
    - Muted mountain relief
    - Pale blue oceans
    - White polar ice

    Because of its low visual contrast and balanced color palette, it is widely used as a background layer in scientific publications.

    Dataset:

    [Natural Earther II](https://www.naturalearthdata.com/downloads/10m-raster-data/10m-natural-earth-2/)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Workflow

    The reproduction consists of four steps:

    1. Read the Natural Earth GeoTIFF raster.
    2. Convert raster bands into an RGB image.
    3. Create an Arctic orthographic projection using Cartopy.
    4. Render the raster within the projected coordinate system.

    The final result reproduces the cartographic style used in the original publication and provides a foundation for adding scientific datasets in subsequent notebooks.
    """)
    return


@app.cell
def _():
    from pathlib import Path

    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import rasterio

    return Path, ccrs, cfeature, np, pd, plt, rasterio


@app.cell
def _(Path):
    # Project paths. Adjust these paths according to your local data layout.
    ROOT = Path.cwd()
    DATA_DIR = ROOT / "data" / "raw" / "natural_earth"
    FIG_DIR = ROOT / "figures"
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # Natural Earth II raster file.
    # Depending on the downloaded package, the filename may be NE2_HR_LC_SR_W.tif
    # or NE1_HR_LC_SR_W.tif. Put the file under data/raw/natural_earth/.
    tif_candidates = [
        DATA_DIR / "NE2_HR_LC_SR_W.tif",
        DATA_DIR / "NE2_HR_LC_SR_W_DR.tif",
    ]

    TIF_PATH = next(
        (path for path in tif_candidates if path.exists()), tif_candidates[0]
    )
    OUT_PNG = FIG_DIR / "001_arctic_natural_earth.png"
    OUT_PDF = FIG_DIR / "001_arctic_natural_earth.pdf"

    TIF_PATH
    return OUT_PDF, OUT_PNG, TIF_PATH


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Load Natural Earth Raster

    The Natural Earth raster is distributed as a multi-band GeoTIFF.

    Rasterio is used to read the RGB channels and extract the geographic bounds required for plotting.
    """)
    return


@app.cell
def _(np, rasterio):
    def read_rgb_geotiff(tif_path):
        """Read a Natural Earth GeoTIFF as an RGB/RGBA image and geographic extent."""
        with rasterio.open(tif_path) as src:
            image = src.read()
            image = np.moveaxis(image, 0, -1)

            # Keep RGB/RGBA bands only. Some files may include extra bands.
            if image.shape[-1] > 4:
                image = image[..., :4]

            # Convert integer image to float for stable plotting.
            if np.issubdtype(image.dtype, np.integer):
                image = image.astype(float) / np.iinfo(image.dtype).max

            extent = [
                src.bounds.left,
                src.bounds.right,
                src.bounds.bottom,
                src.bounds.top,
            ]

        return image, extent

    return (read_rgb_geotiff,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Arctic Orthographic Projection

    The orthographic projection represents the Earth as viewed from space.

    By placing the projection center at:

    - Longitude = 0°
    - Latitude = 90°

    the Arctic Ocean becomes the visual focus of the map.

    This projection is commonly used in cryosphere and polar-climate studies.

    ## Reproduced Basemap

    The raster is rendered in geographic coordinates
    (Plate Carrée) and then projected into the Arctic orthographic view.

    Gridlines and coastlines are added to improve geographic readability while preserving the minimalist style of the original figure.


    ## Plotting function

    To promote code reuse and maintain consistency across the `geo-gallery` project, we encapsulate the plotting workflow into a reusable function.

    The most important parameters are:

    - `central_longitude`: Specifies the central meridian of the orthographic projection and effectively controls the rotation of the Arctic view.
    - `central_latitude=90`: Sets the projection center at the North Pole.
    - `min_latitude`: Determines the southernmost latitude included in the map. Lower values increase the visible area and enlarge the circular footprint of the projection.
    - `gridline_color`: Controls the appearance of geographic gridlines. White gridlines generally provide the best readability against the Natural Earth II ocean colors.
    """)
    return


@app.cell
def _(ccrs, cfeature, plt, read_rgb_geotiff):
    def plot_arctic_basemap(
        tif_path,
        min_latitude=55,
        central_longitude=0,
        figsize=(8, 8),
        dpi=300,
        add_coastline=True,
        add_gridlines=True,
        title=None,
    ):
        """Plot a circular Arctic basemap using Natural Earth raster data."""
        image, extent = read_rgb_geotiff(tif_path)

        projection = ccrs.Orthographic(
            central_longitude=central_longitude,
            central_latitude=90,
        )

        fig = plt.figure(figsize=figsize, dpi=dpi)
        ax = plt.axes(projection=projection)

        # Restrict the map to the Arctic region. Orthographic projection keeps the circular boundary.
        # ax.set_extent([-180, 180, min_latitude, 90], crs=ccrs.PlateCarree())

        ax.imshow(
            image,
            origin="upper",
            extent=extent,
            transform=ccrs.PlateCarree(),
            interpolation="bilinear",
            zorder=0,
        )

        if add_coastline:
            ax.coastlines(linewidth=0.45, color="0.25", zorder=3)
            ax.add_feature(cfeature.BORDERS, linewidth=0.15, edgecolor="0.35", zorder=3)

        if add_gridlines:
            gl = ax.gridlines(
                linewidth=0.35,
                color="white",
                alpha=0.65,
                linestyle="-",
                zorder=2,
            )
            gl.xlocator = plt.FixedLocator(range(-180, 181, 30))
            gl.ylocator = plt.FixedLocator(range(50, 91, 10))

        if title:
            ax.set_title(title, fontsize=12, pad=8)

        return fig, ax

    return (plot_arctic_basemap,)


@app.cell
def _(OUT_PDF, OUT_PNG, TIF_PATH, plot_arctic_basemap, plt):
    if not TIF_PATH.exists():
        raise FileNotFoundError(
            f"Cannot find Natural Earth raster: {TIF_PATH}\n"
            "Please download Natural Earth II raster and place the .tif file under "
            "data/raw/natural_earth/."
        )

    fig, ax = plot_arctic_basemap(
        TIF_PATH,
        min_latitude=55,
        central_longitude=0,
        figsize=(8, 8),
        dpi=300,
        title="Arctic basemap from Natural Earth",
    )

    fig.savefig(OUT_PNG, dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(OUT_PDF, bbox_inches="tight", pad_inches=0.03)
    plt.show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Optional: Overlay Synthetic Scientific Layers

    The original pygis article noted that additional thematic layers—such as retrogressive thaw slump (RTS) activity, wildfire occurrence, or other environmental indicators—can be overlaid on top of the basemap once the corresponding datasets are available.

    To illustrate the visualization workflow, we use synthetic data in this notebook. The same approach can later be applied to real observational or model-derived datasets.

    For example, a typical input table may have the following structure:

    ```text
    lon,lat,value,kind
    120.5,68.2,3.1,rts
    -135.2,66.7,2.4,fire
    """)
    return


@app.cell
def _(np, pd):
    def make_synthetic_arctic_points(n=180, seed=42):
        """Create synthetic Arctic points for layer-overlay demonstration."""
        rng = np.random.default_rng(seed)
        lon = rng.uniform(-180, 180, n)
        lat = rng.uniform(58, 82, n)
        value = rng.gamma(shape=2.0, scale=1.5, size=n)
        kind = rng.choice(["rts", "fire"], size=n, p=[0.55, 0.45])
        return pd.DataFrame({"lon": lon, "lat": lat, "value": value, "kind": kind})

    return (make_synthetic_arctic_points,)


@app.cell
def _(make_synthetic_arctic_points):
    points = make_synthetic_arctic_points()
    points.head()
    return (points,)


@app.cell
def _(OUT_PNG, TIF_PATH, ccrs, plot_arctic_basemap, plt, points):
    efig, eax = plot_arctic_basemap(
        TIF_PATH,
        min_latitude=55,
        central_longitude=0,
        figsize=(8, 8),
        dpi=300,
        title="Arctic basemap with synthetic overlay layers",
    )

    rts = points.query("kind == 'rts'")
    fire = points.query("kind == 'fire'")

    eax.scatter(
        rts["lon"],
        rts["lat"],
        c=rts["value"],
        s=8 + rts["value"] * 8,
        cmap="Purples",
        alpha=0.75,
        linewidths=0.15,
        edgecolors="white",
        transform=ccrs.PlateCarree(),
        zorder=5,
        label="RTS-like trend",
    )

    eax.scatter(
        fire["lon"],
        fire["lat"],
        c=fire["value"],
        s=7 + fire["value"] * 7,
        cmap="YlOrRd",
        alpha=0.65,
        linewidths=0.1,
        edgecolors="white",
        transform=ccrs.PlateCarree(),
        zorder=6,
        label="Fire-like frequency",
    )

    eax.legend(loc="lower left", frameon=True, framealpha=0.85, fontsize=8)
    overlay_png = OUT_PNG.with_name("001_arctic_natural_earth_overlay.png")
    efig.savefig(overlay_png, dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Summary and Future Directions

    In this notebook, we reproduced the cartographic foundation of the Arctic visualization presented in Tian et al. (2026) and discussed in the pygis article. The workflow was developed with reusability in mind and can serve as a template for future Earth science visualization projects.

    Specifically, we accomplished three objectives:

    1. Reproduced the Arctic orthographic basemap using the Natural Earth II raster dataset;
    2. Encapsulated the plotting workflow into a reusable function suitable for the `geo-gallery` project;
    3. Demonstrated how additional scientific layers can be overlaid using synthetic point datasets.

    The resulting basemap provides a clean, publication-quality geographic framework that preserves spatial context while remaining visually unobtrusive. This makes it particularly well suited for displaying environmental, cryospheric, oceanographic, and geophysical datasets.

    Several extensions can be explored in future notebooks, including:

    - Retrogressive thaw slump (RTS) activity and area-change trends;
    - Arctic wildfire occurrence and burn-scar inventories;
    - Permafrost extent and classification maps;
    - Glacier and ice-sheet inventories;
    - River sediment concentration and flux observations;
    - Watershed and drainage-basin boundaries;
    - Oceanographic observations and climate indicators;
    - Seismic station distributions and earthquake catalogs;
    - Tomographic models and other geophysical inversion results.

    In addition to adding new thematic layers, future reproductions may focus on more complex figure layouts, such as multi-panel Arctic visualizations similar to those used in the original publication. By separating the cartographic foundation from the scientific overlays, the workflow presented here can be readily adapted to a wide range of Earth science applications while maintaining a consistent visual style across the `geo-gallery` collection.

    ## References

    Tian, S., Li, D., Zhang, T. et al. (2026).
    Increasing river sediment concentration and flux across the pan-Arctic.
    Nature Geoscience, 19, 565–572.
    https://doi.org/10.1038/s41561-026-01960-z

    Natural Earth Data:
    https://www.naturalearthdata.com

    pygis WeChat article:

    https://mp.weixin.qq.com/s?__biz=MzY5MzI4ODMyMg==&mid=2247483747&idx=1&sn=cc4b3b232e5a7f74fbb7af7907afa8fa
    """)
    return


if __name__ == "__main__":
    app.run()
