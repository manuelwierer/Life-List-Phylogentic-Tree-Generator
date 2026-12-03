# Life-List-Phylogentic-Tree-Generator
A Python script that draws a taxonomic tree from the Catalogue of Life (CoL). The tree can show the species on your life list, or every taxon in a chosen group (e.g. all Animals).
## What it does

- Reads a CoL download in ColDP, Darwin Core Archive or TextTree format. Zipped or unpacked both work.
- Matches the names in your life list against CoL. It resolves synonyms, suggests corrections for misspelt names and attaches unknown species to their genus.
- Builds the tree from the matched names, or from one or more clades in CoL.
- Draws branches of equal length even where the classification has uneven depth. This is done in the layout, so the data is not changed.
- Exports SVG, HTML (interactive: zoom, search, details per taxon), PNG, JPG, TIFF and PDF.
- Writes a report (what was matched, problems, statistics) and a CSV of your list with accepted names and full classification.
- Checks the size of every output file and the free disk space before writing anything.

## Requirements

- Python 3 (tested with 3.14)
- `pip install cairosvg pillow` (only needed for PNG, JPG, TIFF and PDF)
- The font set in `FONT`, installed on the system (found via `fc-match`)

## Usage

1. Download the Catalogue of Life from https://www.catalogueoflife.org/data/download (ColDP recommended) and put it in `data/`.
2. Put your life list in `data/lifelist.csv` (see below).
3. Edit the settings at the top of `lifelist_tree.py`.
4. Run:

```
python3 lifelist_tree.py
```

The first run builds a lookup cache from the catalogue, which takes a few minutes for the full CoL. Later runs take seconds. To force a new cache:

```
python3 lifelist_tree.py --rebuild-cache
```

Output goes to `output/`.

## Life list format

A CSV with scientific name, date, latitude and longitude. If there is a header line, the columns can be in any order. Times are ignored.

```
date,latitude,longitude,scientific name
2025-05-01 13:00:00 UTC,48.5018146897,10.8672725782,Barbarea
2025-05-31 14:00:44 UTC,48.3208675038,10.94785586,Carduus defloratus
```

Only the name column is required. If the columns are not detected correctly, set them with `LIFELIST_COLUMNS`.

## Settings

All settings are at the top of the script, in seven blocks:

1. Files: input paths, output folder, export formats
2. Safety limits: maximum file size, minimum free disk space, raster size, cache size, number of boxes
3. Tree content: life list or clade tree, root, depth, ranks shown
4. Name matching: fuzzy matching, genus fallback, homonyms, date formats
5. Look: preset, layout, branch lengths, font, labels, boxes, colours, connections, title, legend
6. Export details: HTML options, resolution, compression
7. Advanced: cache, extra fields, common-name languages, rank order

Main options:

- `LAYOUT`: `rectangular`, `circular`, `tree`, `hierarchical`, `orthogonal`, `organic`
- `BRANCH_LENGTH_MODE`: `equalized`, `rank`, `aligned_tips`, `depth`
- `STYLE_PRESET`: `none`, `dark`, `minimal`, `print`, `blueprint`, `pastel`, `field-guide`
- `COLOR_MODE`: `rank`, `clade`, `depth`, `single`

To draw a clade without your observations, set `TREE_SOURCE = "clade"`, `CLADES = ["Bryozoa"]` and `LIFELIST_PATH = ""`. If you keep a life list loaded, taxa you have not observed are faded (`UNOBSERVED_OPACITY`).

## License

Taxonomic data: Catalogue of Life, CC BY 4.0. Cite the CoL version you use.
