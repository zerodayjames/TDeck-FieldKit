# Building your own offline maps for the T-Deck

Start with one public landmark and two zoom levels. You should be able to see the landmark **with Wi-Fi and GPS off** before you spend time filling a card. No firmware rebuild is required. The radio sends a position, not a basemap.

- [Option 1: Browser download](#option-1-browser-download) — no coding, PNG files, coverage depends on the provider’s cache.
- [Option 2: USGS Topo](#option-2-usgs-topo) — a Python helper for a small US topographic pack, plus notes on our larger build.
- [Install and check the card](#install-and-check-the-card) — the same final steps for both.

**Privacy:** The provider can see the area you request during preparation. Use a public landmark rather than your home, avoid sharing screenshots of the selection, and keep tile paths, shell history and checksums private. Work outside your Git checkout. SD files are not encrypted by Field Kit.

## Option 1: Browser download

1. On your computer create an empty folder called `tiles`. Use a dedicated folder, not your entire drive or card: the site asks for permission to write files.
2. In desktop Chrome or Edge, open [t413’s Map Tile Downloader](https://t413.com/p/projects/MapTileDl/maps.html), linked by [WadaMesh](https://wadamesh.com/). Read the [tool’s coverage and limits](https://t413.com/p/projects/MapTileDl/). Click **Open Folder**, select that empty `tiles` folder and allow writing there. The tool writes numbered zoom directories directly inside it.
3. Pan until the landmark is centered. Start with **Radius (km)** of 2, **Min Zoom** 12 and **Max Zoom** 13. Leave **Cache-only Fetching** enabled. Check the selection and tile count, then click **Download … Tiles**. Keep the tab open until it finishes.
4. Open the folder. Look for a numbered zoom folder, then a numbered column, then numbered `.png` images. Open several. If nothing downloaded, the cache may lack that location or zoom. Try a lower zoom or use Option 2 in the US. Don’t assume the preview proves the files were saved.
5. Keep source credits, including [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) for OSM data. Use only providers permitting offline packs. Do not point bulk tools at the [standard OpenStreetMap tile servers](https://operations.osmfoundation.org/policies/tiles/).

## Option 2: USGS Topo

Use [The National Map](https://apps.nationalmap.gov/viewer/) to find a public US landmark. Record latitude first, then longitude in decimal degrees (west is negative). The example below uses the National Mall in Washington, DC, not our coverage area.

1. From GitHub’s **main** branch, open [usgs.py](maps/usgs.py), click **Download raw file**, and save it in a new local folder. Use [Python 3.11 or newer](https://www.python.org/downloads/). Open a terminal in that folder. On Windows you can substitute `py` for `python3`.
2. Preview the tile count. This command makes no network requests and writes no maps:

```sh
python3 usgs.py 38.89 -77.035 12 13
```

3. Replace the two coordinates with your own public test point when ready. Install Pillow in a virtual environment, then request the map. On Windows use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install Pillow
.venv/bin/python usgs.py 38.89 -77.035 12 13 --download pilot
```

4. Wait for **Complete**. The example produces 18 JPEGs in `pilot/tiles` and a private `pilot/SHA256SUMS`. Each zoom gets a 3 × 3 block around the chosen tile, **not a fixed radius**. Higher zooms cover less ground. Open samples before copying. On error, don’t use partial output; check service availability and retry later with a new folder name.

The helper requests one 768 × 768 [USGS Topo map export](https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/export) per zoom in Web Mercator, checks the returned bounds and splits it into 256 × 256 JPEGs. Credit: U.S. Geological Survey, National Geospatial Program. Check [service metadata](https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer) for current coverage and credits. A valid JPEG doesn’t guarantee useful local detail.

**How our regional build differed:** We used [exportTiles](https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/exportTiles) jobs, not repeated small image requests. For a regional pipeline, split coverage into rectangles under the service’s current tile limit. Set `exportBy=LevelID`, supply zoom levels and a Web Mercator extent, request a tile package with CompactV2 storage, then check job completion before downloading the `.tpkx`. Keep a private record of completed jobs. Inside the package, each bundle groups up to 128 × 128 tiles. Read the [CompactV2 index](https://github.com/Esri/raster-tiles-compactcache) to locate each image. Add its column to the bundle’s starting column for X and its row to the starting row for Y. Decode, check dimensions, convert to baseline JPEG and write the XYZ layout below. A `.tpkx` itself cannot be copied straight to the card. The included pilot avoids that extraction step; it is not a regional downloader.

## Install and check the card

1. **Choose zooms:** try 8–10 for regional context, 11–13 for towns and 14–16 for local detail where available. Start small. For the same geographic area, each additional zoom can roughly quadruple the tile count.
2. **Prepare a spare microSD.** Back up its contents privately, confirm the drive identity and inspect its filesystem and free space. Our tested configuration was 32 GB, FAT32, 8 KiB allocation units. If already suitable, don’t reformat. For a blank spare, use the OS disk utility, select only the confirmed card, choose FAT32 and 8192-byte units if offered. Formatting destroys existing contents. If those options aren’t available, use a known compatible card rather than guessing.
3. **Copy just `tiles` to the card root** using your file manager. Do not overwrite an existing pack. The following are patterns; `z`, `x` and `y` are numbers, not literal folder names:

```text
card root/
  tiles/
    z/x/y.png     Browser
    z/x/y.jpg     USGS
```

4. **Verify the copy.** Compare counts and sizes, then check hashes. For the USGS example on Linux, run `sha256sum -c /absolute/path/to/pilot/SHA256SUMS` from the card root; on macOS use `shasum -a 256 -c /absolute/path/to/pilot/SHA256SUMS`. Substitute the actual manifest path. Every entry must report OK. Keep the manifest on the computer.
5. Safely eject, power off the T-Deck, insert the card and boot. Leave Wi-Fi and GPS off. In map settings turn on **Tiles from SD card**. Look for **Map tiles: microSD**. Pan to your landmark at a downloaded zoom, compare roads or water against a reference, then change zoom and reboot to check persistence. Pan outside coverage; missing detail is expected.

### Troubleshooting

- **Blank everywhere:** check for `tiles/tiles/`, `pilot/tiles/` or an unextracted archive on the card. Verify the card is mounted and you’re viewing the downloaded area and zoom.
- **Unexpected map:** the loader checks `/maps/osm/z/x/y.png` before `/tiles/z/x/y.png` and then `/tiles/z/x/y.jpg`. Try a clean spare card to rule out older overlapping packs.
- **Wrong place:** use XYZ, not flipped TMS rows. Check longitude signs and latitude/longitude order. Renaming an extension doesn’t convert an image.
- **Only some zooms work:** verify those folders exist. Cache-only downloads may be incomplete. The native Field Kit view won’t automatically fill gaps.
- **Card fills early:** see our measured allocation example below.

## Why our offline map didn’t fit on a 32 GB card

The images added up to about 11.6 GB. Our first space estimate for the same files on a card with 32 KiB allocation units came to about **34.5 GB**. Both numbers were right.

We were working with over a million small raster tiles, not one large map file. Even a very small tile consumes a whole allocation unit. Across this many files, the difference between image bytes and space on the card mattered more than the size printed on the card.

## How this relates to location privacy

The sender transmits a position when authorized. The receiver draws it over a local basemap. The radios don't exchange the map itself. A receiver without the correct tiles can still receive coordinates; the terrain, roads or trails around that point may be blank.

A second privacy issue appears when the viewer pans beyond its downloaded coverage. A request for a missing tile identifies the square on the map being viewed, even when the radio message was encrypted. That isn't necessarily the operator's current position, but it's information we didn't want to send automatically. Stock WadaMesh can fill missing tiles over a network on supported boards. Field Kit disables native automatic fetching and selects the SD tile source during the initial profile migration. This is a source-level control, not a traffic audit of every app on the device. It doesn't encrypt the SD card.

## Checks for scaling up

1. **Choose an area, not an address.** For a first test, use an unrelated public area. Select an overview and enough detail for your use. We tested zooms 3 through 16. Zoom 16 alone accounted for most of our files. Start small before building a region.
2. **Use a source that permits offline use.** We used USGS Topo export packages, extracted raster tiles from the packages and checked sample images before scaling up. Source credit: U.S. Geological Survey, National Geospatial Program. Check the particular layer's permissions, attribution, coverage and export limits. No imagery is redistributed here.
3. **Stage on a desktop.** Preserve XYZ ordering: `tiles/{z}/{x}/{y}.jpg` from the card root for our tested layout. The braces are placeholders. We used 256 × 256 JPEGs. Check sample landmarks at several levels; a flipped Y axis or swapped X/Y can produce valid files that draw the wrong place.
4. **Keep a local manifest.** Record `z,x,y,path,bytes,sha256` per tile. Compare expected and produced tiles, retry missing batches and validate file integrity before copying. A tile filename is geographic data. Don't publish the manifest.
5. **Estimate actual allocation.** For each file, round its byte length up to the next multiple of the card's allocation unit, then sum. Allow additional room for directories, filesystem metadata and other files. An archive's compressed size is not the required space.
6. **Test the card before a large copy.** We used FAT32 with 8 KiB allocation units on a 32 GB card. That is an observed configuration, not a requirement for every card. Back up the card privately first. Never format an unidentified card or overwrite unrelated contents. Do not copy another unit's identity, chats or settings along with the tiles.
7. **Verify after writing.** Compare each destination file's length and SHA-256 against the local manifest, safely eject, then test on the device with Wi-Fi and GPS off. Select SD tiles and pan to a known public landmark. Check multiple zoom levels and a point outside coverage. An empty area is preferable to an unexpected network fetch. To test for network activity, use independent network observation; a blank screen alone proves nothing.

## Measured example, geography withheld

| Allocation unit | Estimated tile space, decimal GB |
| --- | ---: |
| 4 KiB | 13.70 |
| 8 KiB | 15.79 |
| 16 KiB | 20.56 |
| 32 KiB | 34.52 |

These are estimates from actual file sizes, not four separate physical card tests. The completed build and a verified SD copy each matched the expected tile count. The operator checked map rendering on hardware. We did not validate every pixel, every route or every zoom on every device. This is a basemap, not turn-by-turn navigation.

## What we left out

No card images, tile indexes, bounding boxes, device names, GPS tracks, card serials, filesystem identifiers, map screenshots, service job IDs or original download logs. Share your method and aggregate results instead of the area you visit.