# Why our offline map didn't fit on a 32 GB card

The images added up to about 11.6 GB. Our first space estimate for the same files on a card with 32 KiB allocation units came to about **34.5 GB**. Both numbers were right.

We were working with over a million small raster tiles, not one large map file. Even a very small tile consumes a whole allocation unit. Across this many files, the difference between image bytes and space on the card mattered more than the size printed on the card.

## How this relates to location privacy

The sender transmits a position when authorized. The receiver draws it over a local basemap. The radios don't exchange the map itself. A receiver without the correct tiles can still receive coordinates; the terrain, roads or trails around that point may be blank.

A second privacy issue appears when the viewer pans beyond its downloaded coverage. A request for a missing tile identifies the square on the map being viewed, even when the radio message was encrypted. That isn't necessarily the operator's current position, but it's information we didn't want to send automatically. Stock WadaMesh can fill missing tiles over a network on supported boards. Field Kit disables native automatic fetching and selects the SD tile source during the initial profile migration. This is a source-level control, not a traffic audit of every app on the device. It doesn't encrypt the SD card.

## Recreate the workflow for your area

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
