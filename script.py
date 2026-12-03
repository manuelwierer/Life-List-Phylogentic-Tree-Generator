#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
LIFE LIST TREE  -  a customisable tree of life from the Catalogue of Life + your life list

  Run:        python3 lifelist_tree.py            (first run builds a cache, later runs are fast)
              python3 lifelist_tree.py --rebuild-cache
  Needs:      pip install cairosvg pillow         (only for PNG/JPG/TIFF/PDF)
  Catalogue:  ColDP recommended (richest data); Darwin Core Archive and TextTree also work.
              The .zip can stay zipped.
  Life list:  CSV with scientific name, date, latitude, longitude - in any column order if there
              is a header line (e.g. "date,latitude,longitude,scientific name"). Dates like
              2025-05-01, 2025-05-01 13:00:00 UTC, 01.05.2025 are all fine.

  Settings:   text in "quotes", lists in [brackets], True/False with capital letter,
              colours as hex codes: "#000000" black, "#ffffff" white, "#808080" grey.
              Change only what is above "END OF SETTINGS".
"""
# =====1. FILES==============================================================================
CATALOGUE_PATH = "data/catalogue_of_life_coldp.zip" # .zip, unpacked folder, or .txtree file
CATALOGUE_FORMAT = "auto" # "auto", "coldp", "dwca", "texttree"
LIFELIST_PATH = "data/lifelist.csv" # "" = no life list (only draw a clade, see section 3); "data/lifelist.csv" = your life list file
LIFELIST_COLUMNS = "auto" # "auto" (from header/content) or e.g. {"date": 1, "lat": 2, "lon": 3, "name": 4}   (1 = first column)
OUTPUT_DIR = "output"
OUTPUT_BASENAME = "tree_of_life" # -> tree_of_life.svg, tree_of_life.png, ...
EXPORT_FORMATS = ["svg", "html", "png", "pdf"] # any of: svg html pdf png jpg tiff
WRITE_REPORT = True # report: what happened, problems, statistics
WRITE_MATCHED_CSV = True  # your list + accepted names + full classification
WRITE_NEWICK = False # tree for other phylogeny programs
OVERWRITE_EXISTING = False # False = write tree_of_life_1.svg etc. instead
# =====2. SAFETY LIMITS=====================================================================
MAX_OUTPUT_FILE_MB = 1000 # no single file larger than this
MIN_FREE_DISK_GB = 5 # always leave this much free disk space
MAX_RASTER_MEGAPIXELS = 500 # PNG/JPG/TIFF size limit (100 MP ~ 10000 x 10000 px)
AUTO_REDUCE_RASTER = True # True = lower the resolution to fit, False = skip the file
MAX_CACHE_GB = 6 # limit for the lookup database (full CoL needs ~1-2 GB)
MAX_TREE_NODES = 100000 # stop if the tree would have more boxes 
# ===== 3. WHAT GOES INTO THE TREE============================================================
TREE_SOURCE = "lifelist" # "lifelist" = what you observed; "clade" = everything in CLADES from CoL (observed ones highlighted)
# IMPORTANT NOTICE: if you want to crate a tree that only contains the catalogue of life data and none of your own observations 
# either set LIFELIST_PATH = "" or UNOBSERVED_OPACITY = 1.0
# otherwise all the boxes turn semi transparent (beacause by default groups that you have not observed are faded out a bit to
# highlight groups you've observed)
CLADES = [] # e.g. ["Bryozoa"], ["Sphagnum", "Arcellinida"]; with "lifelist"; this restricts the list, e.g. ["Bryophyta"] = only mosses
CLADE_LOWEST_RANK = "variety" # how deep a clade tree goes: "species", "genus", "family" ...
TREE_ROOT = "auto" # "auto" (lowest common group), "full" (Biota), or a name: "Animalia"
AUTO_ROOT_EXTRA_LEVELS = 0 # extra levels above the automatic root
RANKS_TO_SHOW = ["kingdom", "phylum", "class", "order", "family", "genus", "species", "subspecies", "variety", "form"] # or "all"
COLLAPSE_SINGLE_CHILD_CHAINS = False # drop boxes with only one child ...
NEVER_COLLAPSE_RANKS = ["kingdom", "phylum", "class", "order", "family", "genus"] # ... except these
CHILD_ORDER = "alphabetical" # "alphabetical", "size_desc", "size_asc"
# ===== 4. NAME MATCHING=====================================================================
FUZZY_MATCHING = True # suggest corrections for misspelt names
FUZZY_CUTOFF = 0.85 # similarity needed for a suggestion (0..1)
AUTO_ACCEPT_FUZZY = False  # True = use the best suggestion automatically ...
FUZZY_AUTO_ACCEPT = 0.93 # ... if at least this similar
FALLBACK_TO_GENUS = True # unknown species -> attach to its genus
HOMONYM_PREFERENCE = ["Plantae", "Animalia", "Fungi", "Chromista", "Protozoa", "Bacteria", "Archaea", "Viruses"]  # "Morus" plant vs. bird
DATE_FORMATS = ["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d", "%d.%m.%y", "%Y-%m", "%m.%Y", "%Y"] # times like "13:00:00 UTC" are ignored
# =====5.  LOOK=====================================================================
# STYLE_PRESET:
# "none" use exactly the settings below
# "dark" dark background, light text, nord colours
# "minimal" no boxes, thin grey curved lines
# "print" black and grey, black borders, no gradients
# "blueprint" white lines on dark blue
# "pastel" soft colours, pill-shaped boxes, curved lines
# "field-guide" earth colours per group on cream paper
STYLE_PRESET = "none"
# =====layout=====================================================================
# LAYOUT:         
# "rectangular" classic dendrogram (use ORIENTATION)  
# "circular" radial, root in the middle
# "tree" a real tree: trunk at the bottom, crown of tapering branches    
# "hierarchical" org-chart: one row per level, upright labels, long lists of species stacked in columns (compact and readable)
# "orthogonal" indented outline like a file browser - best for very big lists
#  "organic" every group circles around its parent, like a living organism
LAYOUT = "tree"
ORIENTATION = "left-right" # rectangular/hierarchical: "left-right", "right-left", "top-down", "bottom-up"
# BRANCH_LENGTH_MODE  (solves the uneven-subdivision problem without touching the data)
# "equalized" every root-to-tip path has the same length, shared evenly along the path
# "rank" one fixed column per rank (all families in one line, all genera in the next)
# "aligned_tips" tips line up, inner boxes pushed towards the tips
# "depth" every connection the same length (Cytoscape-like, deep groups stick out)
BRANCH_LENGTH_MODE = "equalized"
RANK_LENGTH_WEIGHT = {"default": 1.0} # e.g. {"species": 1.6} = longer last branch
DEPTH_SPACING = "auto" # "auto" (never overlap) or pixels per length unit
DEPTH_SPACING_MULTIPLIER = 1.15 # 1.0 tight ... 1.5 airy
MIN_DEPTH_GAP = 36 # min. space between connected boxes (px)
BREADTH_GAP = 6 # space between neighbouring end boxes
GROUP_GAP = 10 # extra space between neighbouring groups
NODE_ANCHOR = "center" # "center" or "inner" (box starts at its column)
ROTATE_LABELS_VERTICAL = "leaves" # rectangular top-down/bottom-up: "leaves", "all", "none"
CIRCLE_DEGREES = 360 # circular: 360 full circle, 180 fan
CIRCLE_START_ANGLE = -90 # circular: -90 = first branch at the top
CIRCLE_ROOT_AT_CENTER = True
TREE_SPREAD_DEGREES = 170 # tree: width of the crown (90 narrow ... 220 very wide)
TREE_TRUNK_LENGTH = 140 # tree: trunk length (px)
TREE_TAPER = True # tree: branches get thinner towards the tips
TREE_BRANCH_MAX_WIDTH = 28 # tree: trunk thickness ...
TREE_BRANCH_MIN_WIDTH = 1.6 # ... and thinnest twig
TREE_BRANCH_COLOR = "auto" # "auto" (box colours) or e.g. "#5b4636" bark brown
HIER_STACK_LEAVES = 3 # hierarchical: stack end boxes if a parent has more (0 = never)
HIER_INDENT = 18 # hierarchical: indent of stacked columns
HIER_ROW_GAP = 4 # hierarchical: gap inside stacked columns
ORTHO_INDENT = 26 # orthogonal: indent per level (px)
ORTHO_ROW_GAP = 4 # orthogonal: gap between rows
ORGANIC_EDGE_LENGTH = 40 # organic: typical connection length (px, plus box sizes)
ORGANIC_SPACING = 1.0 # organic: >1 = more open, <1 = denser
ORGANIC_ITERATIONS = 300 # organic: more = smoother (slower for huge trees)
# =====font and labels=====================================================================
# FONT: any installed font. Sans-serif ideas: "Noto Sans", "Inter", "Source Sans 3",
# "Fira Sans", "IBM Plex Sans", "Lato", "Open Sans", "DejaVu Sans", "Liberation Sans"
# Serif: "CMU Serif", "Libertinus Serif", "Noto Serif"
FONT = "Inter"
FONT_FILE = "auto" # "auto" finds the font; or a path "fonts/MyFont.ttf"
FONT_FILE_ITALIC = "auto"
BASE_FONT_SIZE = 14
RANK_FONT_SCALE = {"kingdom": 1.7, "phylum": 1.5, "class": 1.35, "order": 1.2, "family": 1.1, "genus": 1.0, "species": 1.0}
LINE_SPACING = 1.2
# Box text. Placeholders: {name} {authorship} {rank} {vernacular} {status} {id} {year} {n_obs}
# {n_species} {n_taxa} {n_children} {first_seen} {last_seen} {extinct} {environment} ...
# "\n" = new line. Keys: a rank, "leaf" (end boxes), "default".
# Examples: "species": "{name} {authorship}\n{vernacular}"   "family": "{name} ({n_species})"
LABEL_TEMPLATE = {"default": "{name}", "species": "{name}", "leaf": "{name}"}
ITALIC_FROM_RANK = "genus" # italics from this rank downwards
TEXT_COLOR = "auto" # "auto" (black/white for contrast) or e.g. "#000000"
# =====boxes=====================================================================
BOX_SHAPE = "rect" # "rounded", "rect", "pill", "none" (text only)
BOX_CORNER_RADIUS = 6
BOX_PADDING_X, BOX_PADDING_Y = 9, 5
BOX_BORDER_COLOR = "auto" # "auto" (darker box colour), "#000000" black, "#ffffff" white
BOX_BORDER_WIDTH = 1.2 # 0 = no border
BOX_BORDER_DARKEN = 0.30 # for "auto": how much darker (0..1)
BOX_INNER_GRADIENT = True # subtle shading inside each box
BOX_INNER_GRADIENT_STRENGTH = 0.22
OBSERVED_BORDER_COLOR = "#000000" # observed taxa: gold "#c8960c", red "#d62828", black "#000000"
OBSERVED_BORDER_WIDTH = 2.6
OBSERVED_LABEL_SUFFIX = "" # e.g. " ★" or " •"
UNOBSERVED_OPACITY = 0.45 # clade trees: fade boxes with nothing observed below
# =====colours=====================================================================
COLOR_MODE = "clade"                 
# "rank" gradient high->low rank, "depth" by position,
# "clade" one colour per group, "single" one colour
# RANK_GRADIENT: a palette name or your own list ["#14324f", ..., "#f4e9a8"]
#   "moss" "ocean" "forest" "peatbog" "sunset" "autumn" "fire" "viridis" "magma"
#   "lavender" "nord" "ice" "earth" "pastel" "grey" "neon"
# "bold" "tableau" "pastel" "earth" "dark" "rainbow" or a list
# CARTOColors Antique 
# "#585377", "#4a8187", "#af6458", "#c49e60", "#736f4c", "#9c9c5e", "#80536b", "#68855b", "#4a6d92", "#ad6a81", "#a18160", "#7b8888"
# CARTOColors Prism
# "#584c8f", "#1a6c9c", "#39a7a5", "#0f8554", "#72ae48", "#ecac0a", "#e17c05", "#cc5a43", "#cc3d5f", "#993966", "#ad4ea9", "#666666"
# Paul Tol Banded
# "#D2D1E2", "#C1A7C4", "#AD7BA4", "#93C7EC", "#6DA1D6", "#3E79BD", "#B8D29E", "#7BB47D", "#2C925B", "#F4A937", "#EB7121", "#D9070D"
# ColorBrewer
# "#A6CEE3", "#1F78B4", "#B2DF8A", "#33A02C", "#FB9A99", "#E31A1C", "#FDBF6F", "#FF7F00", "#CAB2D6", "#6A3D9A", "#FFFF99", "#B15928"
# Botanical Field Guide 
# "#2f4858", "#3b6e8c", "#5b9aa0", "#8ab17d", "#52796f", "#a3b18a", "#d9ae61", "#e08e45", "#c86446", "#9e4747", "#8c5372", "#6d597a", "#b5838d", "#7f7f7f"
# Nordic Mineral
# "#2b4162", "#4c6b8a", "#7899b3", "#4e807d", "#7aa698", "#5f7a53", "#94a668", "#c9b36b", "#d49456", "#bf6b50", "#9c4a54", "#825474", "#a8829a", "#8d99ae"
# Extended Tol-Inspired Muted
# "#332288", "#88CCEE", "#44AA99", "#117733", "#999933", "#DDCC77", "#CC6677", "#882255", "#AA4499", "#4477AA", "#6699CC", "#EE8866", "#BB5566", "#997700", "#BBBBBB"
RANK_GRADIENT = "#2f4858", "#3b6e8c", "#5b9aa0", "#8ab17d", "#52796f", "#a3b18a", "#d9ae61", "#e08e45", "#c86446", "#9e4747", "#8c5372", "#6d597a", "#b5838d", "#7f7f7f"
CLADE_COLOR_RANK = "phylum" # "clade" mode: which rank gets its own colour
CLADE_PALETTE = "#2f4858", "#3b6e8c", "#5b9aa0", "#8ab17d", "#52796f", "#a3b18a", "#d9ae61", "#e08e45", "#c86446", "#9e4747", "#8c5372", "#6d597a", "#b5838d", "#7f7f7f"
CLADE_LIGHTNESS = (0.05, 0.75) # dark (root side) .. light (tips)
SINGLE_COLOR = "#2a8c82"
RANK_COLOR_OVERRIDE = {} # e.g. {"kingdom": "#000000", "species": "#ffffff"}
# =====connections=====================================================================
EDGE_SHAPE = "elbow" # "elbow" (right angles), "curved", "straight"
ELBOW_POSITION = 0.5 # where the elbow bends (0..1)
EDGE_COLOR_MODE = "child" # "child", "parent", "fixed"
EDGE_FIXED_COLOR = "#7d7d7d" # for "fixed": black "#000000", grey "#7d7d7d"
EDGE_DARKEN = 0.10 # darken edges a bit (negative = lighter)
EDGE_OPACITY = 1.0
EDGE_WIDTH_MODE = "rank" # "rank", "fixed" (EDGE_WIDTH), "subtree" (thicker = more taxa)
EDGE_WIDTH = 1.6
EDGE_WIDTH_BY_RANK = {"kingdom": 4.5, "phylum": 3.8, "class": 3.2, "order": 2.6,
                      "family": 2.1, "genus": 1.7, "species": 1.3, "default": 1.5}
EDGE_STYLE_BY_RANK = {} # e.g. {"species": {"dash": "4 3", "color": "#999999", "width": 1}}
EDGE_LABELS = False # write text on every connection ...
EDGE_LABEL_TEMPLATE = "{rank}" # ... e.g. the rank of the box it leads to
EDGE_LABEL_FONT_SIZE = 9
EDGE_LABEL_COLOR = "#666666"
# =====canvas, title, legend=====================================================================
BACKGROUND = "#ffffff" # "#ffffff", "#14171c" (dark), "transparent" (not for jpg)
MARGIN = 60
TITLE = "My Life List" # placeholders: {n_species} {n_taxa} {n_obs} {first_date}
SUBTITLE = "{n_species} species · {n_obs} observations · {first_date} – {last_date}"
FOOTER = "Taxonomy: {col_title} {col_version} · generated {today}" # {last_date} {today} {n_nodes}
TITLE_FONT_SIZE, SUBTITLE_FONT_SIZE, FOOTER_FONT_SIZE = 36, 18, 11
TITLE_COLOR = "#1b1b1b"
SHOW_LEGEND = True
LEGEND_FONT_SIZE = 13
# =====6. EXPORT DETAILS=====================================================================
HTML_PAGE_TITLE = "My Life List – Tree of Life"
HTML_SEARCH_BOX = True
HTML_EMBED_FONT = True # font inside the HTML (looks the same everywhere, ~0.5 MB)
HTML_TAXON_LINK = "https://www.catalogueoflife.org/data/taxon/{id}"   # "" = no link
HTML_SHOW_COORDINATES = True # privacy: False hides observation coordinates
HTML_COORDINATE_DECIMALS = 3 # 2 = ~1 km, 3 = ~100 m
RASTER_DPI = 200 # 96 screen, 300 print
JPG_QUALITY = 92
TIFF_COMPRESSION = "tiff_lzw" # "tiff_lzw", "tiff_deflate", "none"
PDF_FIT_MAX_PAGE = True # shrink huge PDFs to the 200-inch viewer limit (still vector)
# =====7. ADVANCED===========================================================================
CACHE_DIR = "cache"
EXTRA_FIELDS = ["extinct", "environment", "code", "namestatus", "publishedinyear", "link",
                "scrutinizer", "temporalrangeend", "nomenclaturalcode", "taxonremarks"]  # change = new cache
LOAD_VERNACULAR = True
VERNACULAR_LANGUAGES = ["eng", "deu"]   # [] = all languages
RANK_ORDER = [
    "superdomain", "domain", "subdomain", "realm", "subrealm",
    "superkingdom", "kingdom", "subkingdom", "infrakingdom",
    "superphylum", "phylum", "subphylum", "infraphylum", "parvphylum",
    "microphylum", "nanophylum", "superclass", "gigaclass", "megaclass",
    "class", "subclass", "infraclass", "subterclass", "parvclass",
    "megacohort", "supercohort", "cohort", "subcohort", "infracohort",
    "gigaorder", "magnorder", "grandorder", "mirorder", "superorder",
    "order", "nanorder", "hypoorder", "minorder", "suborder", "infraorder",
    "parvorder", "section zoology", "subsection zoology", "falanx",
    "gigafamily", "megafamily", "grandfamily", "superfamily", "epifamily",
    "family", "subfamily", "infrafamily", "supertribe", "tribe", "subtribe",
    "infratribe", "supergenus", "genus", "subgenus", "infragenus",
    "supersection botany", "section botany", "subsection botany", "series",
    "subseries", "species aggregate", "species", "subspecies",
    "infraspecific name", "variety", "subvariety", "form", "subform",
    "cultivar", "strain",
]
# =====END OF SETTINGS  -  nothing below needs to be changed=================================

import base64
import colorsys
import csv
import datetime as dt
import difflib
import gzip
import hashlib
import html
import io
import json
import math
import os
import platform
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import time
import unicodedata
import zipfile
from collections import Counter, OrderedDict, defaultdict

CACHE_VERSION = 3
sys.setrecursionlimit(20000)
csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))


# -----------------------------------------------------------------------------
#  Logging / report collection
# -----------------------------------------------------------------------------

class SafetyStop(Exception):
    """Raised when a safety limit would be exceeded."""


class RunLog:
    def __init__(self):
        self.t0 = time.time()
        self.sections = OrderedDict()
        self.warnings = []
        self.timings = OrderedDict()
        self.outputs = []      # (path, bytes, note)
        self.skipped = []      # (format, reason)

    def step(self, msg):
        print(f"\n== {msg}", flush=True)

    def info(self, msg):
        print(f"   {msg}", flush=True)

    def warn(self, msg):
        self.warnings.append(msg)
        print(f"   WARNING: {msg}", flush=True)

    def add(self, section, line=""):
        self.sections.setdefault(section, []).append(line)

    def timer(self, name, start):
        self.timings[name] = time.time() - start


LOG = RunLog()


def fmt_bytes(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024


def fmt_secs(s):
    return f"{s:.1f} s" if s < 120 else f"{s / 60:.1f} min"


# -----------------------------------------------------------------------------
#  Safe file writing (size + free disk space checks BEFORE writing)
# -----------------------------------------------------------------------------

def unique_path(path):
    if OVERWRITE_EXISTING or not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    i = 1
    while os.path.exists(f"{base}_{i}{ext}"):
        i += 1
    return f"{base}_{i}{ext}"


def check_disk(directory, nbytes, what, check_file_limit=True):
    if check_file_limit and nbytes > MAX_OUTPUT_FILE_MB * 1024 ** 2:
        raise SafetyStop(f"{what} would be {fmt_bytes(nbytes)}, more than "
                         f"MAX_OUTPUT_FILE_MB = {MAX_OUTPUT_FILE_MB} MB. Not written.")
    os.makedirs(directory, exist_ok=True)
    free = shutil.disk_usage(directory).free
    if free - nbytes < MIN_FREE_DISK_GB * 1024 ** 3:
        raise SafetyStop(f"{what} ({fmt_bytes(nbytes)}) would leave less than "
                         f"MIN_FREE_DISK_GB = {MIN_FREE_DISK_GB} GB free on the disk "
                         f"(free now: {fmt_bytes(free)}). Not written.")


def safe_write(path, data, what):
    if isinstance(data, str):
        data = data.encode("utf-8")
    directory = os.path.dirname(os.path.abspath(path))
    path = unique_path(path)
    check_disk(directory, len(data), what)
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    LOG.outputs.append((path, len(data), what))
    LOG.info(f"wrote {path}  ({fmt_bytes(len(data))})")
    return path


# -----------------------------------------------------------------------------
#  Ranks
# -----------------------------------------------------------------------------

RANK_ALIASES = {"section": "section botany", "subsection": "subsection botany",
                "supersection": "supersection botany", "subsp.": "subspecies",
                "ssp.": "subspecies", "var.": "variety", "f.": "form",
                "forma": "form", "infraspecies": "infraspecific name",
                "species aggr.": "species aggregate", "aggregate": "species aggregate"}
RANK_INDEX = {r: i for i, r in enumerate(RANK_ORDER)}


def norm_rank(r):
    r = (r or "").strip().lower().replace("_", " ")
    r = RANK_ALIASES.get(r, r)
    return r if r in RANK_INDEX else ("unranked" if r in ("", "other", "unranked", "no rank", "clade") else r)


def rank_idx(r):
    return RANK_INDEX.get(r)


SPECIES_IDX = RANK_INDEX.get("species", 10 ** 6)


def is_species_or_below(r):
    i = rank_idx(r)
    return i is not None and i >= SPECIES_IDX and r != "species aggregate"


# -----------------------------------------------------------------------------
#  Scientific name parsing
# -----------------------------------------------------------------------------

_RANK_MARKERS = {"subsp.": "subsp.", "ssp.": "subsp.", "subsp": "subsp.", "var.": "var.",
                 "var": "var.", "f.": "f.", "fo.": "f.", "forma": "f.", "subvar.": "subvar.",
                 "subf.": "subf.", "nothosubsp.": "nothosubsp.", "nothovar.": "nothovar.",
                 "agg.": "agg.", "aggr.": "agg.", "s.l.": "agg.", "s.str.": "agg."}
_AUTHOR_PARTICLES = {"van", "von", "de", "da", "du", "der", "den", "le", "la", "del", "della",
                     "dos", "das", "ex", "in", "et", "and", "d'", "di", "ter", "zu"}
_EPITHET_RE = re.compile(r"[a-zß-öø-ÿ][a-zß-öø-ÿ\-']*")
_SUBGENUS_RE = re.compile(r"\([A-Z][a-zß-ÿ\-]+\)")
_UNCERTAIN = {"cf.", "cf", "aff.", "aff", "?", "nr.", "prope"}
_UNSPECIFIC = {"sp.", "spp.", "sp", "spp", "spec.", "species", "indet.", "indet", "sp.indet."}


def parse_name(s):
    """Split 'Genus species subsp. x Author, 1900' into (canonical, authorship)."""
    toks = (s or "").replace("\u00a0", " ").split()
    if not toks:
        return "", ""
    canon = [toks[0]]
    i = 1
    if toks[0] in ("×", "x", "+") and len(toks) > 1:
        canon = ["×", toks[1]]
        i = 2
    if i < len(toks) and _SUBGENUS_RE.fullmatch(toks[i]) and i + 1 < len(toks) \
            and toks[i + 1][:1].islower():
        i += 1                                   # skip subgenus in parentheses
    n_epi, prev_marker = 0, False
    while i < len(toks):
        t = toks[i]
        tl = t.lower()
        if tl in _RANK_MARKERS and n_epi >= 1:
            canon.append(_RANK_MARKERS[tl]); prev_marker = True; i += 1; continue
        if t in ("×", "x") and i + 1 < len(toks) and toks[i + 1][:1].islower():
            canon.append("×"); i += 1; continue
        if _EPITHET_RE.fullmatch(t) and tl not in _AUTHOR_PARTICLES and (n_epi < 3 or prev_marker):
            canon.append(t); n_epi += 1; prev_marker = False; i += 1; continue
        break
    while canon and canon[-1] in _RANK_MARKERS.values() and len(canon) > 1:
        canon.pop()
    return " ".join(canon), " ".join(toks[i:])


def make_key(canon):
    s = unicodedata.normalize("NFKD", canon).encode("ascii", "ignore").decode()
    parts = [p for p in s.lower().split() if p not in _RANK_MARKERS.values() and p not in ("×", "x", "+")]
    return " ".join(parts)


def split_name(sciname, authorship=""):
    sciname = (sciname or "").strip()
    authorship = (authorship or "").strip()
    if authorship and sciname.endswith(authorship) and len(sciname) > len(authorship):
        sciname = sciname[: -len(authorship)].strip()
    canon, auth2 = parse_name(sciname)
    return canon, authorship or auth2


def description_year(authorship, extra):
    y = (extra or {}).get("publishedinyear")
    if y and str(y)[:4].isdigit():
        return int(str(y)[:4])
    m = re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", authorship or "")
    return int(m[-1]) if m else None


# -----------------------------------------------------------------------------
#  Reading the CoL source (zip / folder / single file)
# -----------------------------------------------------------------------------

class Source:
    def __init__(self, path):
        self.path = path
        self.zf = None
        if os.path.isdir(path):
            self.members = []
            for root, _dirs, files in os.walk(path):
                for fn in files:
                    self.members.append(os.path.join(root, fn))
        elif zipfile.is_zipfile(path):
            self.zf = zipfile.ZipFile(path)
            self.members = [n for n in self.zf.namelist() if not n.endswith("/")]
        else:
            self.members = [path]

    def find(self, *basenames):
        wanted = [b.lower() for b in basenames]
        by_base = {}
        for m in self.members:
            by_base.setdefault(os.path.basename(m).lower(), m)
        for w in wanted:
            if w in by_base:
                return by_base[w]
        return None

    def open_text(self, member):
        if self.zf:
            raw = self.zf.open(member)
            if member.lower().endswith(".gz"):
                raw = gzip.GzipFile(fileobj=raw)
            return io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        if member.lower().endswith(".gz"):
            return gzip.open(member, "rt", encoding="utf-8", errors="replace", newline="")
        return open(member, encoding="utf-8", errors="replace", newline="")

    def size(self, member):
        if self.zf:
            return self.zf.getinfo(member).file_size
        return os.path.getsize(member)

    def read_small(self, member, limit=200000):
        with self.open_text(member) as f:
            return f.read(limit)


def norm_col(h):
    return h.strip().strip('"').lstrip("\ufeff").split(":")[-1].strip().lower()


def iter_table(src, member):
    """Yield (header_index_dict, row_list) for a TSV/CSV member, streaming."""
    f = src.open_text(member)
    header_line = f.readline().rstrip("\r\n")
    delim = "\t" if "\t" in header_line else ("," if header_line.count(",") >= header_line.count(";") else ";")
    headers = [norm_col(h) for h in header_line.split(delim)]
    idx = {h: i for i, h in enumerate(headers) if h}
    if delim == "\t":
        def rows():
            with f:
                for line in f:
                    line = line.rstrip("\r\n")
                    if line:
                        yield line.split("\t")
    else:
        def rows():
            with f:
                for r in csv.reader(f, delimiter=delim):
                    if r:
                        yield r
    return idx, rows()


def getter(idx, *names):
    for n in names:
        if n in idx:
            i = idx[n]
            return lambda r, i=i: r[i].strip() if i < len(r) else ""
    return lambda r: ""


def detect_format(src):
    if CATALOGUE_FORMAT != "auto":
        return CATALOGUE_FORMAT.lower()
    if src.find("nameusage.tsv", "nameusage.txt", "nameusage.csv"):
        return "coldp"
    tx = src.find("taxon.tsv", "taxon.txt", "taxa.txt", "taxon.csv", "taxa.tsv")
    if tx:
        idx, _ = iter_table(src, tx)
        if "taxonid" in idx:
            return "dwca"
        if "nameid" in idx or src.find("name.tsv", "name.txt"):
            return "coldp"
    for m in src.members:
        if m.lower().endswith((".txtree", ".txtree.gz")):
            return "texttree"
    if len(src.members) == 1 or any(m.lower().endswith(".txt") for m in src.members):
        return "texttree"
    raise SafetyStop("Could not recognise the Catalogue of Life format. Set CATALOGUE_FORMAT.")


def read_dataset_metadata(src, fmt):
    meta = {"col_title": "Catalogue of Life", "col_version": "", "col_issued": "", "col_doi": ""}
    m = src.find("metadata.yaml", "metadata.yml", "metadata.json")
    if m:
        txt = src.read_small(m)
        for key, target in (("title", "col_title"), ("version", "col_version"),
                            ("issued", "col_issued"), ("doi", "col_doi")):
            mm = re.search(rf"^{key}\s*:\s*['\"]?(.+?)['\"]?\s*$", txt, re.M)
            if mm:
                meta[target] = mm.group(1).strip()
    m = src.find("eml.xml")
    if m:
        txt = src.read_small(m)
        mm = re.search(r"<title[^>]*>(.*?)</title>", txt, re.S)
        if mm:
            meta["col_title"] = re.sub(r"\s+", " ", mm.group(1)).strip()
        mm = re.search(r"<pubDate>\s*(.*?)\s*</pubDate>", txt, re.S)
        if mm:
            meta["col_issued"] = mm.group(1)
    if meta["col_version"] and meta["col_version"] in meta["col_title"]:
        meta["col_version"] = ""
    return meta


# -----------------------------------------------------------------------------
#  Cache (SQLite) builder
# -----------------------------------------------------------------------------

USAGE_SQL = """CREATE TABLE usage(id TEXT, parent_id TEXT, accepted_id TEXT, name TEXT,
               ckey TEXT, author TEXT, rank TEXT, status TEXT, extra TEXT, extra2 TEXT)"""
SYN_WORDS = ("synonym", "misapplied")


class CacheBuilder:
    BATCH = 50000

    def __init__(self, src, fmt, db_path):
        self.src, self.fmt, self.db_path = src, fmt, db_path
        self.tmp = db_path + ".building"
        self.n_rows = 0
        self.extra_fields = [e.lower() for e in EXTRA_FIELDS]
        self.vern_langs = [v.lower() for v in VERNACULAR_LANGUAGES]

    # -- guards -------------------------------------------------------------
    def guard(self):
        size = os.path.getsize(self.tmp) if os.path.exists(self.tmp) else 0
        stage = self.tmp + ".stage"
        if os.path.exists(stage):
            size += os.path.getsize(stage)
        if size > MAX_CACHE_GB * 1024 ** 3:
            raise SafetyStop(f"Cache grew beyond MAX_CACHE_GB = {MAX_CACHE_GB} GB - stopped.")
        free = shutil.disk_usage(os.path.dirname(os.path.abspath(self.tmp))).free
        if free < MIN_FREE_DISK_GB * 1024 ** 3:
            raise SafetyStop(f"Free disk space fell below MIN_FREE_DISK_GB = {MIN_FREE_DISK_GB} GB "
                             f"while building the cache - stopped.")

    def extras(self, idx, r):
        out = {}
        for e in self.extra_fields:
            i = idx.get(e)
            if i is not None and i < len(r):
                v = r[i].strip()
                if v:
                    out[e] = v
        return json.dumps(out, ensure_ascii=False, separators=(",", ":")) if out else None

    def insert(self, con, table, rows, ncols):
        con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * ncols)})", rows)
        self.n_rows += len(rows)
        self.guard()
        print(f"\r   ... {self.n_rows:,} rows", end="", flush=True)

    # -- main ---------------------------------------------------------------
    def build(self):
        for p in (self.tmp, self.tmp + ".stage"):
            if os.path.exists(p):
                os.remove(p)
        est = sum(self.src.size(m) for m in self.src.members) * 0.9
        check_disk(os.path.dirname(os.path.abspath(self.tmp)), int(est), "Cache database",
                   check_file_limit=False)
        con = sqlite3.connect(self.tmp)
        for p in ("PRAGMA journal_mode=OFF", "PRAGMA synchronous=OFF", "PRAGMA temp_store=FILE",
                  "PRAGMA cache_size=-200000"):
            con.execute(p)
        con.execute(USAGE_SQL)
        con.execute("CREATE TABLE vernacular(taxon_id TEXT, name TEXT, lang TEXT)")
        con.execute("CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT)")
        try:
            if self.fmt == "coldp":
                self.load_coldp(con)
            elif self.fmt == "dwca":
                self.load_dwca(con)
            elif self.fmt == "texttree":
                self.load_texttree(con)
            else:
                raise SafetyStop(f"Unknown CATALOGUE_FORMAT '{self.fmt}'")
            print()
            if LOAD_VERNACULAR and self.fmt != "texttree":
                self.load_vernacular(con)
                print()
            LOG.info("creating search indexes ...")
            con.execute("CREATE INDEX ix_id ON usage(id)")
            self.guard()
            con.execute("CREATE INDEX ix_parent ON usage(parent_id)")
            con.execute("CREATE INDEX ix_ckey ON usage(ckey)")
            con.execute("CREATE INDEX ix_vern ON vernacular(taxon_id)")
            self.guard()
            meta = read_dataset_metadata(self.src, self.fmt)
            meta.update({"format": self.fmt, "source": os.path.abspath(self.src.path),
                         "built": dt.datetime.now().isoformat(timespec="seconds"),
                         "complete": "1"})
            con.executemany("INSERT INTO meta VALUES (?,?)", list(meta.items()))
            con.commit()
            con.close()
        except BaseException:
            con.close()
            for p in (self.tmp, self.tmp + ".stage"):
                if os.path.exists(p):
                    os.remove(p)
            raise
        stage = self.tmp + ".stage"
        if os.path.exists(stage):
            os.remove(stage)
        os.replace(self.tmp, self.db_path)

    # -- ColDP --------------------------------------------------------------
    def load_coldp(self, con):
        nu = self.src.find("nameusage.tsv", "nameusage.txt", "nameusage.csv")
        if nu:
            LOG.info(f"reading {os.path.basename(nu)} ({fmt_bytes(self.src.size(nu))}) ...")
            idx, rows = iter_table(self.src, nu)
            g_id, g_par = getter(idx, "id"), getter(idx, "parentid")
            g_st, g_name = getter(idx, "status"), getter(idx, "scientificname")
            g_auth, g_rank = getter(idx, "authorship"), getter(idx, "rank")
            batch = []
            for r in rows:
                status = g_st(r).lower()
                name, auth = g_name(r), g_auth(r)
                canon, auth = split_name(name, auth)
                par = g_par(r) or None
                acc = None
                if any(w in status for w in SYN_WORDS):
                    acc, par = par, None
                batch.append((g_id(r), par, acc, canon, make_key(canon), auth,
                              norm_rank(g_rank(r)), status or "accepted", self.extras(idx, r), None))
                if len(batch) >= self.BATCH:
                    self.insert(con, "usage", batch, 10); batch = []
            if batch:
                self.insert(con, "usage", batch, 10)
            return
        # Taxon.tsv + Name.tsv + Synonym.tsv variant
        nm = self.src.find("name.tsv", "name.txt", "name.csv")
        tx = self.src.find("taxon.tsv", "taxon.txt", "taxon.csv")
        sy = self.src.find("synonym.tsv", "synonym.txt", "synonym.csv")
        if not (nm and tx):
            raise SafetyStop("ColDP: neither NameUsage.tsv nor Taxon.tsv + Name.tsv found.")
        stage = self.tmp + ".stage"
        con.execute(f"ATTACH DATABASE '{stage}' AS st")
        con.execute("CREATE TABLE st.name(id TEXT, name TEXT, ckey TEXT, author TEXT, rank TEXT, extra TEXT)")
        con.execute("CREATE TABLE st.taxon(id TEXT, parent_id TEXT, name_id TEXT, status TEXT, extra TEXT)")
        con.execute("CREATE TABLE st.syn(id TEXT, taxon_id TEXT, name_id TEXT, status TEXT)")
        LOG.info(f"reading {os.path.basename(nm)} ({fmt_bytes(self.src.size(nm))}) ...")
        idx, rows = iter_table(self.src, nm)
        g_id, g_name = getter(idx, "id"), getter(idx, "scientificname")
        g_auth, g_rank = getter(idx, "authorship"), getter(idx, "rank")
        batch = []
        for r in rows:
            canon, auth = split_name(g_name(r), g_auth(r))
            batch.append((g_id(r), canon, make_key(canon), auth, norm_rank(g_rank(r)), self.extras(idx, r)))
            if len(batch) >= self.BATCH:
                self.insert(con, "st.name", batch, 6); batch = []
        if batch:
            self.insert(con, "st.name", batch, 6)
        print()
        con.execute("CREATE INDEX st.ix_n ON name(id)")
        LOG.info(f"reading {os.path.basename(tx)} ({fmt_bytes(self.src.size(tx))}) ...")
        idx, rows = iter_table(self.src, tx)
        g_id, g_par, g_nid = getter(idx, "id"), getter(idx, "parentid"), getter(idx, "nameid")
        g_st = getter(idx, "status", "provisional")
        batch = []
        for r in rows:
            st = g_st(r).lower()
            st = "provisionally accepted" if st in ("true", "provisionally accepted") else "accepted"
            batch.append((g_id(r), g_par(r) or None, g_nid(r), st, self.extras(idx, r)))
            if len(batch) >= self.BATCH:
                self.insert(con, "st.taxon", batch, 5); batch = []
        if batch:
            self.insert(con, "st.taxon", batch, 5)
        print()
        if sy:
            LOG.info(f"reading {os.path.basename(sy)} ({fmt_bytes(self.src.size(sy))}) ...")
            idx, rows = iter_table(self.src, sy)
            g_id, g_tid = getter(idx, "id"), getter(idx, "taxonid")
            g_nid, g_st = getter(idx, "nameid"), getter(idx, "status")
            batch = []
            for r in rows:
                batch.append((g_id(r), g_tid(r), g_nid(r), (g_st(r) or "synonym").lower()))
                if len(batch) >= self.BATCH:
                    self.insert(con, "st.syn", batch, 4); batch = []
            if batch:
                self.insert(con, "st.syn", batch, 4)
            print()
        LOG.info("joining names and taxa ...")
        con.execute("""INSERT INTO usage SELECT t.id, t.parent_id, NULL, n.name, n.ckey, n.author,
                       n.rank, t.status, n.extra, t.extra FROM st.taxon t LEFT JOIN st.name n ON n.id = t.name_id""")
        self.guard()
        con.execute("""INSERT INTO usage SELECT COALESCE(NULLIF(s.id,''), 'syn:'||s.name_id||':'||s.taxon_id),
                       NULL, s.taxon_id, n.name, n.ckey, n.author, n.rank, s.status, n.extra, NULL
                       FROM st.syn s LEFT JOIN st.name n ON n.id = s.name_id""")
        con.commit()
        con.execute("DETACH DATABASE st")
        self.guard()

    # -- Darwin Core Archive -----------------------------------------------
    def load_dwca(self, con):
        tx = self.src.find("taxon.tsv", "taxon.txt", "taxa.txt", "taxon.csv", "taxa.tsv")
        if not tx:
            raise SafetyStop("Darwin Core Archive: no Taxon file found.")
        LOG.info(f"reading {os.path.basename(tx)} ({fmt_bytes(self.src.size(tx))}) ...")
        idx, rows = iter_table(self.src, tx)
        g_id, g_par = getter(idx, "taxonid", "id"), getter(idx, "parentnameusageid")
        g_acc, g_st = getter(idx, "acceptednameusageid"), getter(idx, "taxonomicstatus")
        g_rank, g_name = getter(idx, "taxonrank"), getter(idx, "scientificname")
        g_auth = getter(idx, "scientificnameauthorship")
        batch = []
        for r in rows:
            tid, status, acc = g_id(r), g_st(r).lower(), g_acc(r)
            canon, auth = split_name(g_name(r), g_auth(r))
            par = g_par(r) or None
            is_syn = any(w in status for w in SYN_WORDS) or (acc and acc != tid)
            if is_syn:
                acc_id, par = (acc or par), None
            else:
                acc_id = None
            batch.append((tid, par, acc_id, canon, make_key(canon), auth, norm_rank(g_rank(r)),
                          status or "accepted", self.extras(idx, r), None))
            if len(batch) >= self.BATCH:
                self.insert(con, "usage", batch, 10); batch = []
        if batch:
            self.insert(con, "usage", batch, 10)

    # -- TextTree -----------------------------------------------------------
    def load_texttree(self, con):
        member = None
        for m in self.src.members:
            if m.lower().endswith((".txtree", ".txtree.gz", ".txt", ".txt.gz")):
                member = m
                break
        member = member or self.src.members[0]
        LOG.info(f"reading {os.path.basename(member)} ({fmt_bytes(self.src.size(member))}) ...")
        stack = []     # (level, id)
        unit = None
        batch, n = [], 0
        rank_re = re.compile(r"\[([^\[\]]+)\]\s*$")
        with self.src.open_text(member) as f:
            for raw in f:
                line = raw.rstrip("\r\n")
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                indent = len(line) - len(line.lstrip(" \t"))
                if indent and unit is None:
                    unit = indent
                level = indent // unit if unit else 0
                text = re.sub(r"\{[^{}]*\}", "", line.strip()).strip()
                syn = False
                extinct = False
                while text and text[0] in "=≡≠*†":
                    if text[0] in "=≡≠":
                        syn = True
                    if text[0] == "†":
                        extinct = True
                    text = text[1:].strip()
                rank = ""
                m = rank_re.search(text)
                if m:
                    rank = m.group(1)
                    text = text[: m.start()].strip()
                canon, auth = parse_name(text)
                n += 1
                nid = f"t{n}"
                while stack and stack[-1][0] >= level:
                    stack.pop()
                parent = stack[-1][1] if stack else None
                extra = json.dumps({"extinct": "true"}) if extinct else None
                if syn:
                    batch.append((nid, None, parent, canon, make_key(canon), auth, norm_rank(rank),
                                  "synonym", extra, None))
                else:
                    batch.append((nid, parent, None, canon, make_key(canon), auth, norm_rank(rank),
                                  "accepted", extra, None))
                    stack.append((level, nid))
                if len(batch) >= self.BATCH:
                    self.insert(con, "usage", batch, 10); batch = []
        if batch:
            self.insert(con, "usage", batch, 10)

    # -- vernacular names ----------------------------------------------------
    def load_vernacular(self, con):
        vm = self.src.find("vernacularname.tsv", "vernacularname.txt", "vernacular.txt",
                           "vernacularname.csv", "vernacular.tsv")
        if not vm:
            return
        LOG.info(f"reading {os.path.basename(vm)} ({fmt_bytes(self.src.size(vm))}) ...")
        idx, rows = iter_table(self.src, vm)
        g_t = getter(idx, "taxonid", "id")
        g_n = getter(idx, "name", "vernacularname")
        g_l = getter(idx, "language")
        langs = set(self.vern_langs)
        batch = []
        self.n_rows = 0
        for r in rows:
            lang = g_l(r).lower()
            if langs and lang not in langs:
                continue
            batch.append((g_t(r), g_n(r), lang))
            if len(batch) >= self.BATCH:
                self.insert(con, "vernacular", batch, 3); batch = []
        if batch:
            self.insert(con, "vernacular", batch, 3)


def open_cache(force_rebuild=False):
    src = Source(CATALOGUE_PATH)
    fmt = detect_format(src)
    st = os.stat(CATALOGUE_PATH)
    key = json.dumps([os.path.abspath(CATALOGUE_PATH), st.st_size, int(st.st_mtime), fmt,
                      sorted(e.lower() for e in EXTRA_FIELDS), LOAD_VERNACULAR,
                      sorted(VERNACULAR_LANGUAGES), CACHE_VERSION])
    h = hashlib.sha1(key.encode()).hexdigest()[:12]
    os.makedirs(CACHE_DIR, exist_ok=True)
    db = os.path.join(CACHE_DIR, f"col_index_{fmt}_{h}.sqlite")
    built_now = False
    if force_rebuild and os.path.exists(db):
        os.remove(db)
    if os.path.exists(db):
        try:
            c = sqlite3.connect(db)
            ok = c.execute("SELECT value FROM meta WHERE key='complete'").fetchone()
            c.close()
            if not ok:
                os.remove(db)
        except sqlite3.Error:
            os.remove(db)
    if not os.path.exists(db):
        LOG.info(f"format: {fmt}.  Building the lookup cache (only needed once) ...")
        t = time.time()
        CacheBuilder(src, fmt, db).build()
        LOG.timer("cache build", t)
        built_now = True
        LOG.info(f"cache ready: {db} ({fmt_bytes(os.path.getsize(db))}) in {fmt_secs(time.time() - t)}")
    else:
        LOG.info(f"format: {fmt}.  Using existing cache {db}")
    return Taxonomy(db, fmt), built_now


# -----------------------------------------------------------------------------
#  Taxonomy access
# -----------------------------------------------------------------------------

class Usage:
    __slots__ = ("id", "parent_id", "accepted_id", "name", "ckey", "author", "rank", "status", "extra")

    def __init__(self, row):
        (self.id, self.parent_id, self.accepted_id, self.name, self.ckey, self.author,
         self.rank, self.status, e1, e2) = row
        extra = {}
        for e in (e1, e2):
            if e:
                try:
                    extra.update(json.loads(e))
                except ValueError:
                    pass
        self.extra = extra
        self.name = self.name or "?"
        self.rank = self.rank or "unranked"


class Taxonomy:
    def __init__(self, db, fmt):
        self.db, self.fmt = db, fmt
        self.con = sqlite3.connect(db)
        self.cache = {}
        self.meta = dict(self.con.execute("SELECT key, value FROM meta").fetchall())

    def _rows(self, sql, args):
        out = []
        for row in self.con.execute(sql, args):
            u = self.cache.get(row[0]) if row[2] is None else None
            if u is None:
                u = Usage(row)
                if u.accepted_id is None:
                    self.cache[u.id] = u
            out.append(u)
        return out

    def get(self, tid):
        if tid in self.cache:
            return self.cache[tid]
        rows = self._rows("SELECT * FROM usage WHERE id=?", (tid,))
        acc = [r for r in rows if r.accepted_id is None]
        return (acc or rows or [None])[0]

    def by_key(self, key):
        return self._rows("SELECT * FROM usage WHERE ckey=?", (key,))

    def children(self, tid):
        return self._rows("SELECT * FROM usage WHERE parent_id=? AND accepted_id IS NULL", (tid,))

    def lineage(self, u):
        path, seen = [], set()
        while u is not None and u.id not in seen and len(path) < 300:
            path.append(u)
            seen.add(u.id)
            u = self.get(u.parent_id) if u.parent_id else None
        return path[::-1]

    def accepted_of(self, syn):
        u, steps = syn, 0
        while u is not None and u.accepted_id and steps < 5:
            u = self.get(u.accepted_id)
            steps += 1
        return u if (u is not None and u.accepted_id is None) else None

    def keys_near(self, prefix):
        """All distinct name keys starting with the same 3 letters (for typo search)."""
        prefix = prefix[:3]
        if len(prefix) < 2:
            return []
        hi = prefix[:-1] + chr(ord(prefix[-1]) + 1)
        return [k for (k,) in self.con.execute(
            "SELECT DISTINCT ckey FROM usage WHERE ckey >= ? AND ckey < ? LIMIT 400000", (prefix, hi)) if k]

    def vernacular(self, tid):
        rows = self.con.execute("SELECT name, lang FROM vernacular WHERE taxon_id=?", (tid,)).fetchall()
        if not rows:
            return ""
        order = {l.lower(): i for i, l in enumerate(VERNACULAR_LANGUAGES)}
        rows.sort(key=lambda r: order.get(r[1], 999))
        return rows[0][0]

    def counts(self):
        n_acc = self.con.execute("SELECT COUNT(*) FROM usage WHERE accepted_id IS NULL").fetchone()[0]
        n_syn = self.con.execute("SELECT COUNT(*) FROM usage WHERE accepted_id IS NOT NULL").fetchone()[0]
        n_v = self.con.execute("SELECT COUNT(*) FROM vernacular").fetchone()[0]
        return n_acc, n_syn, n_v


# -----------------------------------------------------------------------------
#  Life list reading
# -----------------------------------------------------------------------------

class Observation:
    __slots__ = ("line", "raw_name", "orig", "date", "date_raw", "lat", "lon", "match", "note")

    def __init__(self, line, raw_name, date, date_raw, lat, lon, note=""):
        self.line, self.raw_name, self.date, self.date_raw = line, raw_name, date, date_raw
        self.lat, self.lon, self.match, self.note = lat, lon, None, note
        self.orig = raw_name


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None, True
    cands = [s]
    if len(s) > 10 and (s[10] in "T "):
        cands.append(s[:10])
    for c in cands:
        for f in DATE_FORMATS:
            try:
                return dt.datetime.strptime(c, f).date(), True
            except ValueError:
                pass
    return None, False


def parse_coord(s, lo, hi):
    s = (s or "").strip().replace(",", ".").replace("°", "")
    if not s:
        return None, True
    try:
        v = float(s)
    except ValueError:
        return None, False
    return (v, True) if lo <= v <= hi else (None, False)


_COL_WORDS = {
    "name": {"scientificname", "scientific name", "scientific_name", "name", "species", "taxon",
             "taxon name", "taxonname", "art", "wissenschaftlicher name", "latin name", "latin"},
    "date": {"date", "datum", "observed_on", "observed on", "eventdate", "event date", "observation date",
             "time_observed_at", "observed", "when"},
    "lat": {"latitude", "lat", "breite", "decimallatitude", "y"},
    "lon": {"longitude", "lon", "lng", "long", "laenge", "länge", "decimallongitude", "x"},
}


def lifelist_columns(rows):
    """Which column is name/date/lat/lon? Uses LIFELIST_COLUMNS, the header line, or the content."""
    def looks_like_header(cols):
        first = rows[0][1]
        return any(i is not None and i < len(first) and first[i].strip()
                   and parse_coord(first[i], -180, 180)[0] is None and parse_date(first[i])[0] is None
                   for i in (cols.get("date"), cols.get("lat"), cols.get("lon")))

    if isinstance(LIFELIST_COLUMNS, dict):
        cols = {k: int(v) - 1 for k, v in LIFELIST_COLUMNS.items()}
        return cols, bool(rows) and looks_like_header(cols)
    if not rows:
        return {"name": 0, "date": 1, "lat": 2, "lon": 3}, False
    first = [c.strip().lower() for c in rows[0][1]]
    found = {}
    for key, words in _COL_WORDS.items():
        for i, c in enumerate(first):
            if c in words and i not in found.values():
                found[key] = i
                break
    if "name" in found:
        return found, True
    # no header: guess from the content of the first rows
    sample = [r for _ln, r in rows[:200]]
    ncol = max(len(r) for r in sample)
    score = {k: [0] * ncol for k in ("date", "num", "text")}
    for r in sample:
        for i, c in enumerate(r):
            c = c.strip()
            if not c:
                continue
            if parse_coord(c, -180, 180)[0] is not None:
                score["num"][i] += 1
            elif parse_date(c)[0] is not None:
                score["date"][i] += 1
            elif re.match(r"^[A-Za-z]", c):
                score["text"][i] += 1
    cols = {"name": max(range(ncol), key=lambda i: score["text"][i])}
    dcols = [i for i in range(ncol) if score["date"][i] and i != cols["name"]]
    if dcols:
        cols["date"] = max(dcols, key=lambda i: score["date"][i])
    nums = [i for i in range(ncol) if score["num"][i] > len(sample) / 3 and i not in cols.values()]
    if len(nums) >= 2:
        cols["lat"], cols["lon"] = nums[0], nums[1]
    header = looks_like_header(cols)
    return cols, header


def read_lifelist(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = "\n".join(l for l in text.splitlines()[:50] if l.strip() and not l.lstrip().startswith("#"))
    try:
        delim = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delim = "\t" if "\t" in sample else (";" if sample.count(";") > sample.count(",") else ",")
    obs, problems = [], defaultdict(list)
    rows = [(ln, r) for ln, r in enumerate(csv.reader(io.StringIO(text), delimiter=delim), start=1)
            if r and "".join(r).strip() and not r[0].lstrip().startswith("#")]
    cols, header = lifelist_columns(rows)
    if header:
        LOG.info(f"header line detected: {rows[0][1]}")
        rows = rows[1:]
    LOG.info("columns: " + ", ".join(f"{k} = column {v + 1}" for k, v in sorted(cols.items(), key=lambda kv: kv[1])))
    n_lines = len(rows) + (1 if header else 0)

    def cell(row, key):
        i = cols.get(key)
        return row[i].strip() if i is not None and i < len(row) else ""

    for ln, row in rows:
        name = cell(row, "name")
        if not name:
            problems["empty name"].append(ln)
            continue
        note = []
        toks = name.split()
        if any(t.lower() in _UNCERTAIN for t in toks):
            note.append("uncertain (cf./aff.) - removed for matching")
            toks = [t for t in toks if t.lower() not in _UNCERTAIN]
        if toks and toks[-1].lower() in _UNSPECIFIC:
            note.append("genus only (sp.)")
            toks = [t for t in toks if t.lower() not in _UNSPECIFIC]
        draw, la_raw, lo_raw = cell(row, "date"), cell(row, "lat"), cell(row, "lon")
        dval, dok = parse_date(draw)
        if not dok:
            problems["unreadable date"].append(f"line {ln}: '{draw}'")
        lat, lok = parse_coord(la_raw, -90, 90)
        lon, look = parse_coord(lo_raw, -180, 180)
        if not (lok and look):
            problems["invalid coordinates"].append(f"line {ln}: '{la_raw}', '{lo_raw}'")
            lat = lon = None
        if (lat is None) != (lon is None):
            lat = lon = None
        o = Observation(ln, " ".join(toks), dval, draw, lat, lon, "; ".join(note))
        o.orig = name
        obs.append(o)
    return obs, problems, delim, n_lines


# -----------------------------------------------------------------------------
#  Name matching
# -----------------------------------------------------------------------------

class Match:
    __slots__ = ("query", "canon", "author", "kind", "usage", "via", "alternatives",
                 "suggestions", "score")

    def __init__(self, query, canon, author):
        self.query, self.canon, self.author = query, canon, author
        self.kind, self.usage, self.via = "unmatched", None, None
        self.alternatives, self.suggestions, self.score = [], [], None


def _norm_author(a):
    a = unicodedata.normalize("NFKD", a or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", a)


def _dedupe(us):
    seen, out = set(), []
    for u in us:
        if u is not None and u.id not in seen:
            seen.add(u.id)
            out.append(u)
    return out


class Matcher:
    def __init__(self, tax):
        self.tax = tax
        self.memo = {}
        self.near_memo = {}

    def _choose(self, cands, author, n_words):
        if len(cands) == 1:
            return cands[0], []
        pref = [p.lower() for p in HOMONYM_PREFERENCE]
        scored = []
        for u in cands:
            s = 0.0
            if author and u.author:
                s += 3 * difflib.SequenceMatcher(None, _norm_author(author), _norm_author(u.author)).ratio()
            if n_words == 1 and not is_species_or_below(u.rank):
                s += 1
            elif n_words == 2 and u.rank == "species":
                s += 2
            elif n_words >= 3 and is_species_or_below(u.rank) and u.rank != "species":
                s += 2
            if u.status == "accepted":
                s += 0.5
            names = {x.name.lower() for x in self.tax.lineage(u)}
            for i, k in enumerate(pref):
                if k in names:
                    s += 0.9 * (len(pref) - i) / len(pref)
                    break
            scored.append((s, u))
        scored.sort(key=lambda x: -x[0])
        return scored[0][1], [u for _, u in scored[1:]]

    def _lookup(self, key, author, n_words, m):
        rows = self.tax.by_key(key) if key else []
        acc = _dedupe([r for r in rows if r.accepted_id is None])
        if acc:
            m.usage, m.alternatives = self._choose(acc, author, n_words)
            return "exact"
        syns = _dedupe([r for r in rows if r.accepted_id])
        if syns:
            syn, _ = self._choose(syns, author, n_words)
            accepted = self.tax.accepted_of(syn)
            if accepted:
                m.usage, m.via = accepted, syn
                others = _dedupe([self.tax.accepted_of(s) for s in syns])
                m.alternatives = [o for o in others if o.id != accepted.id]
                return "synonym"
        return None

    def match(self, raw):
        canon, author = parse_name(raw)
        key = make_key(canon)
        mk = (key, author.lower())
        if mk in self.memo:
            return self.memo[mk]
        m = Match(raw, canon, author)
        n_words = len(key.split())
        kind = self._lookup(key, author, n_words, m)
        if kind:
            m.kind = kind
        elif key and FUZZY_MATCHING:
            pre = key[:3]
            if pre not in self.near_memo:
                self.near_memo[pre] = self.tax.keys_near(pre)
            keys = [k for k in self.near_memo[pre] if k.count(" ") == key.count(" ")]
            close = difflib.get_close_matches(key, keys, n=5, cutoff=FUZZY_CUTOFF)
            for k in close:
                ratio = difflib.SequenceMatcher(None, key, k).ratio()
                rows = self.tax.by_key(k)
                disp = rows[0].name if rows else k
                m.suggestions.append((disp, round(ratio, 3)))
            if close and AUTO_ACCEPT_FUZZY and m.suggestions[0][1] >= FUZZY_AUTO_ACCEPT:
                if self._lookup(close[0], author, n_words, m):
                    m.kind, m.score = "fuzzy", m.suggestions[0][1]
        if m.kind == "unmatched" and FALLBACK_TO_GENUS and n_words >= 2:
            g = Match(raw, canon.split()[0], "")
            if self._lookup(key.split()[0], "", 1, g) and not is_species_or_below(g.usage.rank):
                m.kind, m.usage, m.via = "genus", g.usage, None
        self.memo[mk] = m
        return m


# -----------------------------------------------------------------------------
#  Tree
# -----------------------------------------------------------------------------

class Node:
    __slots__ = ("id", "name", "author", "rank", "status", "extra", "parent", "children", "obs",
                 "observed", "vern", "clade_root", "species_key", "d", "H", "req", "B", "D",
                 "w", "h", "ext_d", "ext_b", "rot", "lines", "fs", "color", "t", "x", "y", "angle",
                 "n_taxa", "n_species", "n_obs", "n_leaves", "faded", "raw_depth", "r_in", "r_out",
                 "theta", "species_set", "stacked", "col_x", "left", "R", "rho", "phi")

    def __init__(self, u=None, name=None):
        self.id = u.id if u else "__root__"
        self.name = u.name if u else name
        self.author = u.author if u else ""
        self.rank = u.rank if u else "unranked"
        self.status = u.status if u else ""
        self.extra = u.extra if u else {}
        self.parent, self.children, self.obs = None, [], []
        self.observed = self.clade_root = self.faded = False
        self.vern, self.species_key = "", None
        self.raw_depth = 0
        self.d = self.H = self.req = self.B = self.D = 0.0
        self.rot = self.angle = self.theta = 0.0
        self.t = 0.0
        self.species_set = set()


def iter_pre(n):
    stack = [n]
    while stack:
        x = stack.pop()
        yield x
        stack.extend(reversed(x.children))


def iter_post(n):
    return reversed(list(iter_pre(n)))


class TreeBuilder:
    def __init__(self, tax, matcher):
        self.tax, self.matcher = tax, matcher
        self.nodes = {}
        self.stats = OrderedDict()

    def _check_size(self):
        if len(self.nodes) > MAX_TREE_NODES:
            raise SafetyStop(f"The tree would have more than MAX_TREE_NODES = {MAX_TREE_NODES:,} boxes. "
                             f"Choose a smaller clade, a higher CLADE_LOWEST_RANK (e.g. 'genus'), "
                             f"or raise the limit.")

    def ensure(self, u):
        lin = self.tax.lineage(u)
        prev = None
        for depth, x in enumerate(lin):
            n = self.nodes.get(x.id)
            if n is None:
                n = Node(x)
                n.raw_depth = depth
                self.nodes[x.id] = n
                if prev is not None:
                    n.parent = prev
                    prev.children.append(n)
                self._check_size()
            prev = n
        return self.nodes[u.id]

    def resolve_clades(self):
        out = []
        for c in CLADES:
            m = self.matcher.match(c)
            if m.usage is None or m.kind == "genus":
                LOG.warn(f"Clade '{c}' not found in the Catalogue of Life"
                         + (f" (did you mean: {', '.join(s for s, _ in m.suggestions)}?)" if m.suggestions else ""))
                continue
            out.append(m.usage)
            LOG.info(f"clade '{c}' -> {m.usage.name} {m.usage.author} [{m.usage.rank}]")
        return out

    def build(self, observations):
        clades = self.resolve_clades() if CLADES else []
        clade_ids = {u.id for u in clades}
        outside = 0
        if TREE_SOURCE == "clade":
            if not clades:
                raise SafetyStop("TREE_SOURCE = 'clade' but no valid clade in CLADES.")
            lowest = rank_idx(norm_rank(CLADE_LOWEST_RANK))
            for cu in clades:
                self.ensure(cu).clade_root = True
                queue = [cu]
                while queue:
                    q = queue.pop()
                    p = self.nodes[q.id]
                    for ch in self.tax.children(q.id):
                        ri = rank_idx(ch.rank)
                        if lowest is not None and ri is not None and ri > lowest:
                            continue
                        if ch.id not in self.nodes:
                            n = Node(ch)
                            n.parent, n.raw_depth = p, p.raw_depth + 1
                            p.children.append(n)
                            self.nodes[ch.id] = n
                            self._check_size()
                        if lowest is None or ri is None or ri < lowest:
                            queue.append(ch)
        for o in observations:
            if o.match is None or o.match.usage is None:
                continue
            u = o.match.usage
            if clade_ids:
                if not ({x.id for x in self.tax.lineage(u)} & clade_ids):
                    outside += 1
                    o.note = (o.note + "; " if o.note else "") + "outside CLADES - not in tree"
                    continue
            n = self.ensure(u)
            n.observed = True
            n.obs.append(o)
        if clade_ids:
            self.stats["observations outside CLADES (not drawn)"] = outside
        if not self.nodes:
            raise SafetyStop("Nothing to draw: no matched taxa.")
        # species keys (computed on the full lineage, before filtering)
        for n in self.nodes.values():
            if n.observed and is_species_or_below(n.rank):
                x = n
                while x is not None and x.rank != "species":
                    x = x.parent
                n.species_key = (x or n).id
        roots = [n for n in self.nodes.values() if n.parent is None]
        if len(roots) > 1:
            root = Node(None, "Life")
            for r in roots:
                r.parent = root
                root.children.append(r)
        else:
            root = roots[0]
        self.stats["boxes before filtering"] = len(self.nodes)
        rd = [n.raw_depth for n in self.nodes.values() if not n.children]
        self.stats["raw leaf depth"] = (min(rd), max(rd), statistics.mean(rd)) if rd else (0, 0, 0)
        # 1) named root
        if TREE_ROOT not in ("auto", "full"):
            hit = [n for n in self.nodes.values() if n.name.lower() == TREE_ROOT.lower()]
            if hit:
                root = hit[0]
                root.parent = None
            else:
                LOG.warn(f"TREE_ROOT '{TREE_ROOT}' not found in the tree - using 'auto'.")
        # 2) rank filter
        shown = None if RANKS_TO_SHOW == "all" else {norm_rank(r) for r in RANKS_TO_SHOW}
        hidden = [0]

        def keep(c):
            return shown is None or c.rank in shown or c.observed or c.clade_root

        def collect(c):
            if keep(c):
                return [c]
            hidden[0] += 1
            out = []
            for g in c.children:
                out.extend(collect(g))
            return out

        def rebuild(n):
            new = []
            for c in n.children:
                new.extend(collect(c))
            for c in new:
                c.parent = n
            n.children = new
            for c in new:
                rebuild(c)

        rebuild(root)
        self.stats["boxes hidden by RANKS_TO_SHOW"] = hidden[0]
        # 3) automatic root
        if TREE_ROOT == "auto":
            chain = [root]
            while len(chain[-1].children) == 1 and not chain[-1].observed and not chain[-1].clade_root:
                chain.append(chain[-1].children[0])
            root = chain[max(0, len(chain) - 1 - AUTO_ROOT_EXTRA_LEVELS)]
            root.parent = None
        # 4) collapse single-child chains
        collapsed = 0
        if COLLAPSE_SINGLE_CHILD_CHAINS:
            never = {norm_rank(r) for r in NEVER_COLLAPSE_RANKS}
            for n in list(iter_pre(root)):
                if (n is not root and len(n.children) == 1 and not n.observed and not n.clade_root
                        and n.rank not in never):
                    p, c = n.parent, n.children[0]
                    p.children[p.children.index(n)] = c
                    c.parent = p
                    collapsed += 1
            self.stats["boxes collapsed (single child)"] = collapsed
        # 5) per-node statistics
        for n in iter_post(root):
            n.n_obs = len(n.obs) + sum(c.n_obs for c in n.children)
            n.n_leaves = 1 if not n.children else sum(c.n_leaves for c in n.children)
            n.n_taxa = int(n.observed) + sum(c.n_taxa for c in n.children)
            s = {n.species_key} if n.species_key else set()
            for c in n.children:
                s |= c.species_set
            n.species_set = s
            n.n_species = len(s)
        # 6) order of branches
        for n in iter_pre(root):
            if CHILD_ORDER == "size_desc":
                n.children.sort(key=lambda c: (-c.n_leaves, c.name.lower()))
            elif CHILD_ORDER == "size_asc":
                n.children.sort(key=lambda c: (c.n_leaves, c.name.lower()))
            else:
                n.children.sort(key=lambda c: c.name.lower())
        all_nodes = list(iter_pre(root))
        for n in all_nodes:
            n.species_set = None
            if n.id != "__root__":
                n.vern = self.tax.vernacular(n.id)
            if TREE_SOURCE == "clade" and observations:
                n.faded = n.n_taxa == 0
        self.stats["boxes in final tree"] = len(all_nodes)
        self.stats["end boxes (leaves)"] = sum(1 for n in all_nodes if not n.children)
        return root, all_nodes


# -----------------------------------------------------------------------------
#  Fonts and text measurement
# -----------------------------------------------------------------------------

def font_stack():
    generic = "serif" if ("serif" in FONT.lower() and "sans" not in FONT.lower()) else "sans-serif"
    return f"{FONT}, {generic}"


def _font_dirs():
    return [os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"),
            "~/.fonts", "~/.local/share/fonts", "/usr/share/fonts", "/usr/local/share/fonts",
            "/Library/Fonts", "~/Library/Fonts", "/System/Library/Fonts", "C:/Windows/Fonts",
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft/Windows/Fonts")]


def find_font(family, italic):
    """Font file for a family name: fontconfig (Linux) first, then a file-name search."""
    family = family.split(",")[0].strip()
    if shutil.which("fc-match"):
        try:
            style = "Italic" if italic else "Regular"
            out = subprocess.run(["fc-match", "-f", "%{file}|%{family}", f"{family}:style={style}"],
                                 capture_output=True, text=True, timeout=10).stdout
            path, _, fams = out.partition("|")
            if path and os.path.exists(path) and family.lower() in fams.lower():
                return path
        except (OSError, subprocess.SubprocessError):
            pass
    key = re.sub(r"[^a-z0-9]", "", family.lower())
    want = ("italic", "it") if italic else ("regular", "roman", "book", "")
    best = None
    for d in _font_dirs():
        d = os.path.expanduser(d)
        if not d or not os.path.isdir(d):
            continue
        for root, _ds, files in os.walk(d):
            for f in files:
                stem, ext = os.path.splitext(f.lower())
                if ext not in (".ttf", ".otf"):
                    continue
                flat = re.sub(r"[^a-z0-9]", "", stem)
                if not flat.startswith(key):
                    continue
                style = flat[len(key):]
                if style in want:
                    return os.path.join(root, f)
                if best is None and not italic and not style:
                    best = os.path.join(root, f)
    return best


class Measurer:
    def __init__(self):
        def pick(setting, italic):
            if setting == "auto":
                return find_font(FONT, italic)
            if setting and not os.path.exists(setting):
                LOG.warn(f"font file not found: {setting}")
                return None
            return setting or None
        self.paths = {"regular": pick(FONT_FILE, False), "italic": pick(FONT_FILE_ITALIC, True)}
        if not self.paths["regular"]:
            LOG.warn(f"font '{FONT}' not found on this computer - text widths are estimated and PNG/PDF "
                     f"use a replacement font. Install it or choose another FONT.")
        self.fonts, self.cache = {}, {}
        try:
            from PIL import ImageFont
            self.IF = ImageFont
        except ImportError:
            self.IF = None
        self.exact = bool(self.IF and self.paths["regular"])

    def _font(self, italic):
        key = "italic" if italic and self.paths["italic"] else "regular"
        if key not in self.fonts:
            self.fonts[key] = self.IF.truetype(self.paths[key], 64)
        return self.fonts[key]

    def width(self, text, size, italic=False):
        k = (text, italic)
        if k not in self.cache:
            if self.exact:
                self.cache[k] = self._font(italic).getlength(text) / 64
            else:
                w = 0.0
                for ch in text:
                    if ch in "iljI.,;:'|!()[]ft -":
                        w += 0.31
                    elif ch in "mwMW":
                        w += 0.86
                    elif ch.isupper():
                        w += 0.70
                    else:
                        w += 0.52
                self.cache[k] = w * 1.04
        return self.cache[k] * size


# -----------------------------------------------------------------------------
#  Colours
# -----------------------------------------------------------------------------

def hex2rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in c)


def mix(a, b, t):
    a, b = hex2rgb(a), hex2rgb(b)
    return rgb2hex(tuple(x + (y - x) * t for x, y in zip(a, b)))


def gradient(stops, t):
    if len(stops) == 1:
        return stops[0]
    t = max(0.0, min(1.0, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return mix(stops[i], stops[i + 1], t - i)


def darken(c, f):
    return mix(c, "#000000", f)


def lighten(c, f):
    return mix(c, "#ffffff", f)


def luminance(c):
    def ch(v):
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in hex2rgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def text_color_for(fill):
    if TEXT_COLOR != "auto":
        return TEXT_COLOR
    if BOX_SHAPE == "none":
        return "#1b1b1b" if BACKGROUND == "transparent" or luminance(BACKGROUND) > 0.4 else "#f2f2f2"
    return "#161616" if luminance(fill) > 0.30 else "#ffffff"


def with_lightness(c, l):
    h, _l, s = colorsys.rgb_to_hls(*hex2rgb(c))
    return rgb2hex(colorsys.hls_to_rgb(h, l, s))


# -----------------------------------------------------------------------------
#  Colour palettes and style presets
# -----------------------------------------------------------------------------

GRADIENTS = {   # high rank (first) -> low rank (last)
    "moss":     ["#14324f", "#1f5f7a", "#2a8c82", "#6fb07f", "#c4d483", "#f4e9a8"],
    "ocean":    ["#0b1d3a", "#123f6b", "#1d6fa3", "#3aa0c8", "#8fd0e0", "#e3f4f7"],
    "forest":   ["#10261b", "#1d4a32", "#2f7046", "#5e9a55", "#a7c77a", "#eef2c8"],
    "peatbog":  ["#2b1d14", "#5a3a22", "#8a5a2b", "#b0843c", "#c9b458", "#e8e3a1"],
    "sunset":   ["#2b1037", "#5c1a5b", "#9b2d5e", "#d9534f", "#f39c5a", "#fde3a7"],
    "autumn":   ["#3b1c0a", "#6e3112", "#a5501b", "#d07c2c", "#e8b04f", "#f7e2a8"],
    "fire":     ["#3d0000", "#7a0000", "#c21807", "#ee5a24", "#f7b731", "#fff3b0"],
    "viridis":  ["#440154", "#414487", "#2a788e", "#22a884", "#7ad151", "#fde725"],
    "magma":    ["#000004", "#3b0f70", "#8c2981", "#de4968", "#fe9f6d", "#fcfdbf"],
    "lavender": ["#241a3d", "#3e2f6b", "#62539c", "#8f83c4", "#c3bce3", "#efecf9"],
    "nord":     ["#2e3440", "#3b4252", "#5e81ac", "#81a1c1", "#88c0d0", "#e5e9f0"],
    "ice":      ["#0d1b2a", "#1b263b", "#415a77", "#778da9", "#b8c6d9", "#e0e1dd"],
    "earth":    ["#2d2117", "#5a4632", "#87704f", "#b39b72", "#d8c9a3", "#f3ecdc"],
    "pastel":   ["#5b6c8f", "#7f9cc0", "#9cc3c9", "#b8dcc0", "#e3e8b4", "#fbf1d2"],
    "grey":     ["#1c1c1c", "#3a3a3a", "#5e5e5e", "#8a8a8a", "#bdbdbd", "#ededed"],
    "neon":     ["#3a0ca3", "#4361ee", "#4cc9f0", "#2ec4b6", "#80ed99", "#e9ff70"],
}
CLADE_PALETTES = {
    "bold":    ["#2a6f97", "#c0392b", "#2e8b57", "#8e44ad", "#d68910", "#16a085", "#a04000",
                "#5d6d7e", "#b03a7a", "#7d8f1e"],
    "tableau": ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f", "#edc948", "#b07aa1",
                "#ff9da7", "#9c755f", "#bab0ac"],
    "pastel":  ["#8fb9d9", "#f2a7a0", "#a8d5ba", "#c9b3e0", "#f6cf8f", "#9fd8d2", "#e6b8a2",
                "#b8c2cc", "#e8b1cf", "#c8d68f"],
    "earth":   ["#6b8e23", "#8b5a2b", "#4f7942", "#b8860b", "#556b2f", "#a0522d", "#708090",
                "#8f9779", "#7b3f00", "#996515"],
    "dark":    ["#1b4965", "#7a1f1f", "#1f5131", "#4a235a", "#7e5109", "#0e6251", "#6e2c00",
                "#2c3e50", "#641e46", "#4d5b11"],
    "rainbow": ["#e6194b", "#f58231", "#ffe119", "#3cb44b", "#42d4f4", "#4363d8", "#911eb4",
                "#f032e6", "#a9a9a9", "#9a6324"],
}

STYLE_PRESETS = {
    "classic": {},
    "dark": {"BACKGROUND": "#14171c", "TITLE_COLOR": "#e8e8e8",
             "RANK_GRADIENT": ["#4a5a7a", "#5873a0", "#6d93bf", "#86b3cf", "#a6d3d6", "#e2efe9"],
             "BOX_BORDER_COLOR": "#0b0d10", "EDGE_DARKEN": -0.15, "OBSERVED_BORDER_COLOR": "#ffd166",
             "EDGE_LABEL_COLOR": "#9aa0a6"},
    "minimal": {"BOX_SHAPE": "none", "EDGE_COLOR_MODE": "fixed", "EDGE_FIXED_COLOR": "#9a9a9a",
                "EDGE_WIDTH_MODE": "fixed", "EDGE_WIDTH": 1.0, "EDGE_SHAPE": "curved",
                "OBSERVED_LABEL_SUFFIX": " •", "SHOW_LEGEND": False},
    "print": {"COLOR_MODE": "rank", "RANK_GRADIENT": "grey", "BOX_BORDER_COLOR": "#000000",
              "BOX_INNER_GRADIENT": False, "EDGE_COLOR_MODE": "fixed", "EDGE_FIXED_COLOR": "#000000",
              "OBSERVED_BORDER_COLOR": "#000000", "OBSERVED_BORDER_WIDTH": 2.6},
    "blueprint": {"BACKGROUND": "#0f3057", "TITLE_COLOR": "#ffffff", "BOX_SHAPE": "rect",
                  "COLOR_MODE": "single", "SINGLE_COLOR": "#0f3057", "BOX_BORDER_COLOR": "#cfe8ff",
                  "BOX_INNER_GRADIENT": False, "TEXT_COLOR": "#eaf4ff", "EDGE_COLOR_MODE": "fixed",
                  "EDGE_FIXED_COLOR": "#9cc9f5", "EDGE_WIDTH_MODE": "fixed", "EDGE_WIDTH": 1.2,
                  "OBSERVED_BORDER_COLOR": "#ffd166"},
    "pastel": {"RANK_GRADIENT": "pastel", "CLADE_PALETTE": "pastel", "BOX_SHAPE": "pill",
               "BOX_BORDER_COLOR": "#ffffff", "BOX_BORDER_WIDTH": 1.5, "EDGE_SHAPE": "curved",
               "OBSERVED_BORDER_COLOR": "#e07a5f"},
    "field-guide": {"COLOR_MODE": "clade", "CLADE_PALETTE": "earth", "BACKGROUND": "#fbf8f1",
                    "BOX_SHAPE": "rect", "BOX_BORDER_COLOR": "#3b3026", "EDGE_COLOR_MODE": "fixed",
                    "EDGE_FIXED_COLOR": "#6b5d4f", "OBSERVED_BORDER_COLOR": "#3b3026"},
}


def apply_preset():
    if not STYLE_PRESET or STYLE_PRESET == "none":
        return
    if STYLE_PRESET not in STYLE_PRESETS:
        LOG.warn(f"unknown STYLE_PRESET '{STYLE_PRESET}' - choose one of {', '.join(STYLE_PRESETS)}")
        return
    g = globals()
    for k, v in STYLE_PRESETS[STYLE_PRESET].items():
        g[k] = v


def palette(value, table, what):
    if isinstance(value, (list, tuple)) and value:
        return list(value)
    if value in table:
        return table[value]
    LOG.warn(f"unknown {what} '{value}' - using '{next(iter(table))}'")
    return next(iter(table.values()))


def clade_colors(value):
    """Group colours: a CLADE_PALETTE name, any RANK_GRADIENT name (e.g. "magma"), or a list."""
    if isinstance(value, str) and value not in CLADE_PALETTES and value in GRADIENTS:
        g = GRADIENTS[value]
        k = 10      # spread 10 group colours along the gradient, skipping its darkest/lightest end
        return [gradient(g, 0.12 + 0.76 * i / (k - 1)) for i in (0, 5, 2, 7, 4, 9, 1, 6, 3, 8)]
    if isinstance(value, str) and value not in CLADE_PALETTES:
        LOG.warn(f"unknown CLADE_PALETTE '{value}' - using 'bold'. Possible: "
                 f"{', '.join(CLADE_PALETTES)}, or any RANK_GRADIENT name")
        return CLADE_PALETTES["bold"]
    return palette(value, CLADE_PALETTES, "CLADE_PALETTE")


def box_border(color):
    if BOX_BORDER_COLOR and BOX_BORDER_COLOR != "auto":
        return BOX_BORDER_COLOR
    return darken(color, BOX_BORDER_DARKEN)


def assign_colors(root, nodes):
    RG = palette(RANK_GRADIENT, GRADIENTS, "RANK_GRADIENT")
    CP = clade_colors(CLADE_PALETTE)
    ranked = sorted({n.rank for n in nodes if rank_idx(n.rank) is not None}, key=rank_idx)
    pos = {r: i / max(1, len(ranked) - 1) for i, r in enumerate(ranked)}
    step = 0.5 / max(1, len(ranked) - 1)
    for n in iter_pre(root):
        if n.rank in pos:
            n.t = pos[n.rank]
        else:
            n.t = min(1.0, (n.parent.t + step) if n.parent else 0.0)
    dmax = max((n.d for n in nodes), default=1) or 1
    legend = []
    if COLOR_MODE == "clade":
        target = norm_rank(CLADE_COLOR_RANK)
        clades = sorted({n.name for n in nodes if n.rank == target})
        cindex = {c: i for i, c in enumerate(clades)}
        lo, hi = CLADE_LIGHTNESS
        for n in iter_pre(root):
            x, cl = n, None
            while x is not None:
                if x.rank == target:
                    cl = x
                    break
                x = x.parent
            if cl is None:
                n.color = with_lightness("#5a6470", 0.22 + 0.4 * n.t)
            else:
                n.color = with_lightness(CP[cindex[cl.name] % len(CP)], lo + (hi - lo) * n.t)
        legend = [(c, with_lightness(CP[i % len(CP)], (lo + hi) / 2))
                  for c, i in cindex.items()]
    else:
        for n in nodes:
            if COLOR_MODE == "depth":
                n.color = gradient(RG, n.d / dmax)
            elif COLOR_MODE == "single":
                n.color = SINGLE_COLOR
            else:
                n.color = gradient(RG, n.t)
        if COLOR_MODE == "rank":
            legend = [(r, RANK_COLOR_OVERRIDE.get(r, gradient(RG, pos[r]))) for r in ranked]
    for n in nodes:
        if n.rank in RANK_COLOR_OVERRIDE:
            n.color = RANK_COLOR_OVERRIDE[n.rank]
    return legend


# -----------------------------------------------------------------------------
#  Labels
# -----------------------------------------------------------------------------

class SafeDict(dict):
    def __missing__(self, k):
        return ""


def node_fields(n):
    dates = sorted(o.date for o in n.obs if o.date)
    year = description_year(n.author, n.extra)
    f = SafeDict({k: v for k, v in (n.extra or {}).items()})
    f.update(name=n.name, authorship=n.author or "", rank=n.rank if n.rank != "unranked" else "",
             status=n.status or "", id=n.id, vernacular=n.vern or "", year=year or "",
             n_obs=n.n_obs or "", n_species=n.n_species or "", n_taxa=n.n_taxa or "",
             n_children=len(n.children) or "", n_leaves=n.n_leaves or "",
             first_seen=dates[0].isoformat() if dates else "",
             last_seen=dates[-1].isoformat() if dates else "")
    return f


def _clean(s):
    s = re.sub(r"\(\s*\)|\[\s*\]|\{\s*\}", "", s)
    return re.sub(r"\s{2,}", " ", s)


def safe_format(tmpl, fields):
    try:
        return tmpl.format_map(fields)
    except (ValueError, IndexError, AttributeError):
        return tmpl


def build_label(n, italic_ok):
    tmpl = (LABEL_TEMPLATE.get(n.rank) or (LABEL_TEMPLATE.get("leaf") if not n.children else None)
            or LABEL_TEMPLATE.get("default") or "{name}")
    tmpl = tmpl.replace("\\n", "\n")
    fields = node_fields(n)
    lines = []
    for tl in tmpl.split("\n"):
        parts = tl.split("{name}")
        segs = []
        for i, p in enumerate(parts):
            txt = _clean(safe_format(p, fields)) if p else ""
            if txt:
                segs.append([txt, False])
            if i < len(parts) - 1:
                segs.append([n.name, italic_ok])
        if not "".join(s for s, _ in segs).strip(" ·-–,:;/|"):
            continue
        segs[0][0] = segs[0][0].lstrip()
        segs[-1][0] = segs[-1][0].rstrip(" ·-–,:;/|")
        segs = [s for s in segs if s[0]]
        lines.append(segs)
    if not lines:
        lines = [[[n.name, italic_ok]]]
    if n.observed and OBSERVED_LABEL_SUFFIX:
        lines[0].append([OBSERVED_LABEL_SUFFIX, False])
    return lines


# -----------------------------------------------------------------------------
#  Layout  -  this is where branch lengths are equalised
# -----------------------------------------------------------------------------

def rank_weight(n):
    return float(RANK_LENGTH_WEIGHT.get(n.rank, RANK_LENGTH_WEIGHT.get("default", 1.0)))


def compute_depth_units(root, nodes):
    """Gives every box a position n.d along the branch direction (in abstract units)."""
    mode = BRANCH_LENGTH_MODE
    # H = longest (weighted) path from a box down to any of its end boxes
    for n in iter_post(root):
        n.H = max((rank_weight(c) + c.H for c in n.children), default=0.0)
    if mode == "depth":
        for n in iter_pre(root):
            n.d = 0.0 if n.parent is None else n.parent.d + rank_weight(n)
    elif mode == "aligned_tips":
        for n in nodes:
            n.d = root.H - n.H
    elif mode == "rank":
        ranked = sorted({n.rank for n in nodes if rank_idx(n.rank) is not None and n is not root}, key=rank_idx)
        col, acc = {}, 0.0
        for r in ranked:
            acc += float(RANK_LENGTH_WEIGHT.get(r, RANK_LENGTH_WEIGHT.get("default", 1.0)))
            col[r] = acc
        pending = {}
        root.d = 0.0
        for n in iter_pre(root):
            if n is not root:
                n.d = col.get(n.rank)
        for n in iter_post(root):          # unranked boxes: halfway to their first ranked child
            if n.d is None:
                ch = [c.d if c.d is not None else pending.get(c.id) for c in n.children]
                ch = [v for v in ch if v is not None]
                pending[n.id] = min(ch) if ch else None
        for n in iter_pre(root):
            if n is root:
                continue
            pd = n.parent.d
            if n.d is None:
                cd = pending.get(n.id)
                n.d = (pd + cd) / 2 if (cd is not None and cd > pd) else pd + 0.5
            if n.d <= pd:                   # strange data (rank below its child): push outwards
                n.d = pd + 0.5
    else:
        # "equalized": every root-to-tip path has the same total length L, and each
        # box takes an even share of what is left of the path below its parent.
        L = root.H or 1.0
        root.d = 0.0
        for n in iter_pre(root):
            for c in n.children:
                w = rank_weight(c)
                c.d = n.d + (L - n.d) * w / (w + c.H)


LAYOUTS = ("rectangular", "circular", "tree", "hierarchical", "orthogonal", "organic")


def root_center():
    return LAYOUT == "tree" or CIRCLE_ROOT_AT_CENTER


def depth_scale(nodes, p_ext, lab_w=None):
    """Pixels per length unit: the smallest scale at which no two connected boxes overlap."""
    if isinstance(DEPTH_SPACING, (int, float)) and not isinstance(DEPTH_SPACING, bool):
        return float(DEPTH_SPACING)
    a = 1.0 if NODE_ANCHOR == "inner" else 0.0
    lab_w = lab_w or {}
    S = 1.0
    for n in nodes:
        for c in n.children:
            dd = max(c.d - n.d, 1e-6)
            need = MIN_DEPTH_GAP + lab_w.get(c.id, 0) + p_ext(n) * (1 + a) / 2 + c.ext_d * (1 - a) / 2
            S = max(S, need / dd)
    return S * DEPTH_SPACING_MULTIPLIER


def _finish(nodes):
    for n in nodes:
        n.angle = 0.0


def layout_hierarchical(root, nodes, meas):
    """Layered org-chart: one row per level, upright labels, bus connections.
    Long lists of end boxes under one parent are stacked into a column."""
    sign = -1 if ORIENTATION == "bottom-up" else 1
    k = HIER_STACK_LEAVES
    for n in nodes:
        n.stacked = bool(k) and len(n.children) > k and all(not c.children for c in n.children)
    for n in iter_post(root):
        own = n.w + BREADTH_GAP
        if n.stacked:
            n.req = max(own, HIER_INDENT + max(c.w for c in n.children) + BREADTH_GAP)
        elif n.children:
            gaps = sum(GROUP_GAP for a, b in zip(n.children, n.children[1:]) if a.children or b.children)
            n.req = max(own, sum(c.req for c in n.children) + gaps)
        else:
            n.req = own

    def assign(n, start):
        if n.stacked:
            n.B = start + n.req / 2
            left = start + (n.req - HIER_INDENT - max(c.w for c in n.children) - BREADTH_GAP) / 2 + HIER_INDENT
            for c in n.children:
                c.B = left + c.w / 2
            n.col_x = left - HIER_INDENT / 2
            return
        if n.children:
            gaps = [GROUP_GAP if (a.children or b.children) else 0 for a, b in zip(n.children, n.children[1:])]
            off = start + (n.req - sum(c.req for c in n.children) - sum(gaps)) / 2
            for i, c in enumerate(n.children):
                assign(c, off)
                off += c.req + (gaps[i] if i < len(gaps) else 0)
            n.B = (n.children[0].B + n.children[-1].B) / 2
        else:
            n.B = start + n.req / 2
    assign(root, 0.0)
    S = depth_scale(nodes, lambda n: n.h)
    for n in iter_pre(root):
        n.D = S * n.d
    for n in nodes:
        if n.stacked:
            D = n.children[0].D
            for c in n.children:
                c.D = D + c.h / 2
                D += c.h + HIER_ROW_GAP
            for c in n.children:
                c.D -= n.children[0].h / 2
    for n in nodes:
        n.x, n.y = n.B, sign * n.D
    _finish(nodes)
    return {"S": S, "alpha": None, "R0": 0.0, "total_b": root.req}


def layout_orthogonal(root, nodes):
    """Indented outline (like a file browser): one row per box, right-angled links."""
    steps = [c.d - n.d for n in nodes for c in n.children if c.d > n.d]
    S = ORTHO_INDENT / max(min(steps, default=1.0), 0.15) if BRANCH_LENGTH_MODE != "depth" else ORTHO_INDENT
    S = min(S, ORTHO_INDENT * 4)
    y = 0.0
    for n in iter_pre(root):
        n.left = n.d * S
        n.x, n.y = n.left + n.w / 2, y + n.h / 2
        y += n.h + ORTHO_ROW_GAP + (GROUP_GAP * 0.5 if n.children and n.parent is not None else 0)
    _finish(nodes)
    return {"S": S, "alpha": None, "R0": 0.0, "total_b": y}


def relax_organic(root, nodes):
    """Organic look: start from the radial layout, then let the connections act like springs
    (rest length from BRANCH_LENGTH_MODE) while boxes push each other apart until nothing
    overlaps. Deterministic - the same input gives the same picture."""
    for n in nodes:
        n.angle = 0.0
    idx = {id(n): i for i, n in enumerate(nodes)}
    X = [n.x for n in nodes]
    Y = [n.y for n in nodes]
    pad = BREADTH_GAP + 4
    hw = [n.w / 2 + pad for n in nodes]
    hh = [n.h / 2 + pad for n in nodes]
    edges = [(idx[id(n)], idx[id(c)], c.d - n.d) for n in nodes for c in n.children]
    if not edges:
        return
    mean_dd = sum(e[2] for e in edges) / len(edges) or 1.0
    rest = [ORGANIC_EDGE_LENGTH * ORGANIC_SPACING * dd / mean_dd
            + (hw[i] + hh[i] + hw[j] + hh[j]) * 0.5 for i, j, dd in edges]
    r0 = idx[id(root)]
    iters = int(max(25, min(ORGANIC_ITERATIONS, 1.5e7 / (len(nodes) * 40 + 1))))
    if iters < ORGANIC_ITERATIONS:
        LOG.info(f"organic layout: {iters} smoothing steps (large tree)")
    cell = 2 * max(max(hw), max(hh))
    for it in range(iters):
        cool = 1.0 - it / iters
        k = 0.5 * cool + 0.05
        for (i, j, _dd), L in zip(edges, rest):
            dx, dy = X[j] - X[i], Y[j] - Y[i]
            d = math.hypot(dx, dy) or 1e-6
            f = k * (d - L) / d
            if i == r0:
                X[j] -= f * dx
                Y[j] -= f * dy
            else:
                X[i] += f * dx * 0.5
                Y[i] += f * dy * 0.5
                X[j] -= f * dx * 0.5
                Y[j] -= f * dy * 0.5
        for _ in range(2):
            grid = defaultdict(list)
            for i in range(len(nodes)):
                grid[(int(X[i] // cell), int(Y[i] // cell))].append(i)
            for (gx, gy), members in grid.items():
                near = []
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        near.extend(grid.get((gx + ox, gy + oy), ()))
                for i in members:
                    for j in near:
                        if j <= i:
                            continue
                        ox_ = hw[i] + hw[j] - abs(X[i] - X[j])
                        oy_ = hh[i] + hh[j] - abs(Y[i] - Y[j])
                        if ox_ <= 0 or oy_ <= 0:
                            continue
                        wi = 0.0 if i == r0 else 0.5
                        wj = 0.0 if j == r0 else 0.5
                        if wi + wj == 0:
                            continue
                        wi, wj = wi / (wi + wj), wj / (wi + wj)
                        if ox_ < oy_:
                            sgn = 1 if X[j] >= X[i] else -1
                            X[i] -= sgn * ox_ * wi
                            X[j] += sgn * ox_ * wj
                        else:
                            sgn = 1 if Y[j] >= Y[i] else -1
                            Y[i] -= sgn * oy_ * wi
                            Y[j] += sgn * oy_ * wj
    for n, x, y in zip(nodes, X, Y):
        n.x, n.y = x, y


# ---- connections for the free layouts ------------------------------------------

def _bez(P, t):
    u = 1 - t
    return (u ** 3 * P[0][0] + 3 * u * u * t * P[1][0] + 3 * u * t * t * P[2][0] + t ** 3 * P[3][0],
            u ** 3 * P[0][1] + 3 * u * u * t * P[1][1] + 3 * u * t * t * P[2][1] + t ** 3 * P[3][1])


def _unit(dx, dy):
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def _readable(deg):
    deg %= 360
    return deg + 180 if 90 < deg < 270 else deg


def free_edge_points(p, c):
    """Bezier control points of a connection in the 'tree' and 'organic' layouts."""
    if LAYOUT == "tree":
        def radial(n):
            return (math.cos(n.theta), math.sin(n.theta))
        if p.parent is None:
            start, up = (0.0, 0.0), (0.0, -1.0)
        else:
            start, up = (p.x, p.y), radial(p)
        end, uc = (c.x, c.y), radial(c)
    else:
        start, end = (p.x, p.y), (c.x, c.y)
        uc = _unit(end[0] - start[0], end[1] - start[1])
        up = _unit(p.x - p.parent.x, p.y - p.parent.y) if p.parent is not None else uc
    L = math.hypot(end[0] - start[0], end[1] - start[1])
    k = L * 0.42
    return [start, (start[0] + up[0] * k, start[1] + up[1] * k), (end[0] - uc[0] * k, end[1] - uc[1] * k), end]


def tree_branch_width(n):
    f = math.sqrt(max(1, n.n_leaves) / max(1, TREE_ROOT_LEAVES[0]))
    return TREE_BRANCH_MIN_WIDTH + (TREE_BRANCH_MAX_WIDTH - TREE_BRANCH_MIN_WIDTH) * f


TREE_ROOT_LEAVES = [1]


def tapered(P, w0, w1, steps=18):
    left, right = [], []
    for i in range(steps + 1):
        t = i / steps
        x, y = _bez(P, t)
        x2, y2 = _bez(P, min(1.0, t + 1e-3)) if t < 1 else (x, y)
        x1, y1 = _bez(P, max(0.0, t - 1e-3))
        nx, ny = _unit(-(y2 - y1), x2 - x1)
        hw = (w0 + (w1 - w0) * t) / 2
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))
    pts = left + right[::-1]
    return "M" + " L".join(f"{f2(x)},{f2(y)}" for x, y in pts) + " Z"


def free_edge_geometry(p, c, width):
    """Returns (svg path, filled?, label x, label y, label angle)."""
    if LAYOUT == "hierarchical":
        sign = -1 if ORIENTATION == "bottom-up" else 1
        if getattr(p, "stacked", False):
            x0, y0 = p.col_x, p.y + sign * p.h / 2
            first = p.children[0]
            ym = y0 + (first.y - sign * first.h / 2 - y0) * ELBOW_POSITION
            d = f"M{f2(p.x)},{f2(y0)} V{f2(ym)} H{f2(x0)} V{f2(c.y)} H{f2(c.x - c.w / 2)}"
            return d, False, (x0 + c.x - c.w / 2) / 2, c.y - 3, 0.0
        y0 = p.y + sign * p.h / 2
        top = min((k.y - sign * k.h / 2) * sign for k in p.children) * sign
        bus = y0 + (top - y0) * ELBOW_POSITION
        y3 = c.y - sign * c.h / 2
        if EDGE_SHAPE == "straight":
            d = f"M{f2(p.x)},{f2(y0)} L{f2(c.x)},{f2(y3)}"
        elif EDGE_SHAPE == "curved":
            d = f"M{f2(p.x)},{f2(y0)} C{f2(p.x)},{f2(bus)} {f2(c.x)},{f2(bus)} {f2(c.x)},{f2(y3)}"
        else:
            d = f"M{f2(p.x)},{f2(y0)} V{f2(bus)} H{f2(c.x)} V{f2(y3)}"
        return d, False, c.x, (bus + y3) / 2, -90.0
    if LAYOUT == "orthogonal":
        kids_left = min(k.left for k in p.children)
        vx = p.left + min(ORTHO_INDENT * 0.5, max(4.0, (kids_left - p.left) * 0.5))
        y0 = p.y + p.h / 2
        if EDGE_SHAPE == "curved":
            r = min(10.0, abs(c.y - y0) / 2, abs(c.left - vx) / 1.0 + 0.01)
            d = (f"M{f2(vx)},{f2(y0)} V{f2(c.y - r)} Q{f2(vx)},{f2(c.y)} {f2(vx + r)},{f2(c.y)} "
                 f"H{f2(c.left)}")
        else:
            d = f"M{f2(vx)},{f2(y0)} V{f2(c.y)} H{f2(c.left)}"
        return d, False, (vx + c.left) / 2, c.y - 3, 0.0
    # tree / organic
    P = free_edge_points(p, c)
    mx, my = _bez(P, 0.55)
    ax, ay = _bez(P, 0.56)
    ang = _readable(math.degrees(math.atan2(ay - my, ax - mx)))
    if LAYOUT == "tree" and TREE_TAPER:
        w0 = tree_branch_width(p) if p.parent is not None else tree_branch_width(c) * 1.25
        return tapered(P, w0, tree_branch_width(c)), True, mx, my, ang
    if EDGE_SHAPE == "straight":
        d = f"M{f2(P[0][0])},{f2(P[0][1])} L{f2(P[3][0])},{f2(P[3][1])}"
        mx, my = (P[0][0] + P[3][0]) / 2, (P[0][1] + P[3][1]) / 2
    else:
        d = "M{},{} C{},{} {},{} {},{}".format(*(f2(v) for pt in P for v in pt))
    return d, False, mx, my, ang


def tree_trunk(root):
    """The trunk of the 'tree' layout: from the root box up to where the crown starts."""
    w = tree_branch_width(root) * 1.25 if TREE_TAPER else None
    P = [(root.x, root.y - root.h / 2), (root.x, root.y * 0.6), (0.0, root.y * 0.3), (0.0, 0.0)]
    if w:
        return tapered(P, w * 1.35, w), True
    return f"M{f2(P[0][0])},{f2(P[0][1])} L0,0", False


def layout(root, nodes, meas):
    if LAYOUT not in LAYOUTS:
        LOG.warn(f"unknown LAYOUT '{LAYOUT}' - using 'rectangular'. Choose one of: {', '.join(LAYOUTS)}")
    circular = LAYOUT in ("circular", "tree", "organic")
    vertical = (not circular) and ORIENTATION in ("top-down", "bottom-up")
    italic_from = rank_idx(norm_rank(ITALIC_FROM_RANK))
    # ---- box sizes
    for n in nodes:
        ri = rank_idx(n.rank)
        n.fs = BASE_FONT_SIZE * float(RANK_FONT_SCALE.get(n.rank, 1.0))
        italic_ok = italic_from is not None and ri is not None and ri >= italic_from
        n.lines = build_label(n, italic_ok)
        widths = [sum(meas.width(t, n.fs, it) for t, it in line) for line in n.lines]
        n.w = max(widths) + 2 * BOX_PADDING_X
        n.h = len(n.lines) * n.fs * LINE_SPACING + 2 * BOX_PADDING_Y
        if LAYOUT in ("hierarchical", "orthogonal"):
            n.rot, n.ext_d, n.ext_b = 0.0, n.h, n.w
        elif circular:
            n.rot = 0.0 if (n is root and root_center()) else 1.0
            n.ext_d, n.ext_b = n.w, n.h
        elif vertical:
            rotate = ROTATE_LABELS_VERTICAL == "all" or (ROTATE_LABELS_VERTICAL == "leaves" and not n.children)
            n.rot = -90.0 if rotate else 0.0
            n.ext_d, n.ext_b = (n.w, n.h) if rotate else (n.h, n.w)
        else:
            n.rot = 0.0
            n.ext_d, n.ext_b = n.w, n.h
    compute_depth_units(root, nodes)
    if LAYOUT == "orthogonal":
        return layout_orthogonal(root, nodes)
    if LAYOUT == "hierarchical":
        return layout_hierarchical(root, nodes, meas)

    # ---- breadth: every subtree gets its own band, so subtrees never overlap
    def gaps_of(n):
        return [GROUP_GAP if (a.children or b.children) else 0 for a, b in zip(n.children, n.children[1:])]

    for n in iter_post(root):
        own = n.ext_b + BREADTH_GAP
        n.req = max(own, sum(c.req for c in n.children) + sum(gaps_of(n))) if n.children else own

    def assign(n, start):
        if n.children:
            gaps = gaps_of(n)
            off = start + (n.req - sum(c.req for c in n.children) - sum(gaps)) / 2
            for i, c in enumerate(n.children):
                assign(c, off)
                off += c.req + (gaps[i] if i < len(gaps) else 0)
            mid = (n.children[0].B + n.children[-1].B) / 2
            half = (n.ext_b + BREADTH_GAP) / 2
            n.B = min(max(mid, start + half), start + n.req - half)
        else:
            n.B = start + n.req / 2

    assign(root, 0.0)
    total_b = root.req
    # ---- depth scale: "auto" = the smallest scale at which no two connected boxes overlap
    a = 1.0 if NODE_ANCHOR == "inner" else 0.0
    lab_w = {}
    if EDGE_LABELS:
        for n in nodes:
            if n.parent is not None:
                txt = _clean(safe_format(EDGE_LABEL_TEMPLATE, node_fields(n))).strip()
                lab_w[n.id] = (meas.width(txt, EDGE_LABEL_FONT_SIZE) + 10) if txt else 0
    root_r = math.hypot(root.w, root.h) / 2
    S = depth_scale(nodes, lambda n: 2 * root_r if (circular and n is root and root_center()) else n.ext_d, lab_w)
    for n in nodes:
        n.D = S * n.d + a * n.ext_d / 2
    if not circular:
        for n in nodes:
            n.r_in, n.r_out = n.D - n.ext_d / 2, n.D + n.ext_d / 2
            if ORIENTATION == "right-left":
                n.x, n.y = -n.D, n.B
            elif ORIENTATION == "top-down":
                n.x, n.y = n.B, n.D
            elif ORIENTATION == "bottom-up":
                n.x, n.y = n.B, -n.D
            else:
                n.x, n.y = n.D, n.B
            n.angle = n.rot
        return {"S": S, "alpha": None, "R0": 0.0, "total_b": total_b}
    # ---- circular: breadth becomes the angle, depth becomes the radius
    deg = TREE_SPREAD_DEGREES if LAYOUT == "tree" else CIRCLE_DEGREES
    arc = math.radians(max(1.0, min(360.0, deg)))
    alpha = arc / total_b
    R0 = 0.0
    for n in nodes:
        if n is root and root_center():
            continue
        need_r = n.ext_b / (alpha * n.req) + n.ext_d / 2        # box must fit into its wedge
        R0 = max(R0, need_r - n.D, n.ext_d / 2 + 2 - n.D)
        if root_center() and n.parent is root:
            R0 = max(R0, root_r + MIN_DEPTH_GAP + n.ext_d / 2 - n.D)
    start = math.radians(-90 - deg / 2 if LAYOUT == "tree" else CIRCLE_START_ANGLE)
    for n in nodes:
        center = n is root and root_center()
        r = 0.0 if center else R0 + n.D
        th = start + n.B * alpha
        n.theta, n.D = th, r
        n.x, n.y = r * math.cos(th), r * math.sin(th)
        if n.rot:
            deg = math.degrees(th) % 360
            n.angle = deg + 180 if 90 < deg < 270 else deg
        else:
            n.angle = 0.0
        n.r_in, n.r_out = (0.0, root_r) if center else (r - n.ext_d / 2, r + n.ext_d / 2)
    if LAYOUT == "organic":
        relax_organic(root, nodes)
    if LAYOUT == "tree":          # the root sits at the foot of the trunk
        root.x, root.y, root.angle = 0.0, TREE_TRUNK_LENGTH + root.h / 2, 0.0
    return {"S": S, "alpha": alpha, "R0": R0, "total_b": total_b}


# -----------------------------------------------------------------------------
#  SVG drawing
# -----------------------------------------------------------------------------

def esc(s):
    return html.escape(str(s), quote=True)


def f2(v):
    r = round(v, 2)
    return str(int(r)) if r == int(r) else f"{r:.2f}".rstrip("0")


def edge_style(c):
    p = c.parent
    if EDGE_COLOR_MODE == "fixed":
        col = EDGE_FIXED_COLOR
    else:
        col = darken((p if EDGE_COLOR_MODE == "parent" else c).color, EDGE_DARKEN)
    if EDGE_WIDTH_MODE == "fixed":
        w = EDGE_WIDTH
    elif EDGE_WIDTH_MODE == "subtree":
        w = EDGE_WIDTH * (1 + 1.6 * math.log10(max(1, c.n_leaves)))
    else:
        w = float(EDGE_WIDTH_BY_RANK.get(c.rank, EDGE_WIDTH_BY_RANK.get("default", EDGE_WIDTH)))
    st = {"color": col, "width": w, "dash": "", "opacity": EDGE_OPACITY}
    st.update(EDGE_STYLE_BY_RANK.get(c.rank, {}))
    if c.faded:
        st["opacity"] = float(st["opacity"]) * UNOBSERVED_OPACITY
    return st


def _T(D, B):
    if ORIENTATION == "right-left":
        return -D, B
    if ORIENTATION == "top-down":
        return B, D
    if ORIENTATION == "bottom-up":
        return B, -D
    return D, B


def edge_geometry(p, c):
    """Path of one connection + position/angle of its label."""
    kids_in = min(k.r_in for k in p.children)
    if LAYOUT != "circular":
        d0, d3 = p.r_out, c.r_in
        dbar = d0 + (kids_in - d0) * ELBOW_POSITION
        lab_ang = -90.0 if ORIENTATION in ("top-down", "bottom-up") else 0.0
        if EDGE_SHAPE == "elbow":
            pts = [_T(d0, p.B), _T(dbar, p.B), _T(dbar, c.B), _T(d3, c.B)]
            d = "M" + " L".join(f"{f2(x)},{f2(y)}" for x, y in pts)
            lx, ly = _T((dbar + d3) / 2, c.B - 3)
        elif EDGE_SHAPE == "curved":
            dm = (d0 + d3) / 2
            P = [_T(d0, p.B), _T(dm, p.B), _T(dm, c.B), _T(d3, c.B)]
            d = (f"M{f2(P[0][0])},{f2(P[0][1])} C{f2(P[1][0])},{f2(P[1][1])} "
                 f"{f2(P[2][0])},{f2(P[2][1])} {f2(P[3][0])},{f2(P[3][1])}")
            lx, ly = _T((dm + d3) / 2 + (d3 - dm) * 0.15, c.B - 3)
        else:
            A, Bp = _T(d0, p.B), _T(d3, c.B)
            d = f"M{f2(A[0])},{f2(A[1])} L{f2(Bp[0])},{f2(Bp[1])}"
            lx, ly = _T(d0 + (d3 - d0) * 0.6, p.B + (c.B - p.B) * 0.6 - 3)
        return d, lx, ly, lab_ang

    def P(r, th):
        return r * math.cos(th), r * math.sin(th)
    r0, r3 = p.r_out, c.r_in
    rbar = r0 + (kids_in - r0) * ELBOW_POSITION
    tp, tc = p.theta, c.theta
    if p.parent is None and root_center():
        tp = tc
    deg = math.degrees(tc) % 360
    lab_ang = deg + 180 if 90 < deg < 270 else deg
    if EDGE_SHAPE == "elbow":
        a0, a1, a2, a3 = P(r0, tp), P(rbar, tp), P(rbar, tc), P(r3, tc)
        arc = ""
        if abs(tc - tp) > 1e-9:
            arc = f"A{f2(rbar)},{f2(rbar)} 0 {1 if abs(tc - tp) > math.pi else 0} {1 if tc > tp else 0} {f2(a2[0])},{f2(a2[1])} "
        d = f"M{f2(a0[0])},{f2(a0[1])} L{f2(a1[0])},{f2(a1[1])} {arc}L{f2(a3[0])},{f2(a3[1])}"
        rm = (rbar + r3) / 2
    elif EDGE_SHAPE == "curved":
        rm = (r0 + r3) / 2
        a0, a1, a2, a3 = P(r0, tp), P(rm, tp), P(rm, tc), P(r3, tc)
        d = f"M{f2(a0[0])},{f2(a0[1])} C{f2(a1[0])},{f2(a1[1])} {f2(a2[0])},{f2(a2[1])} {f2(a3[0])},{f2(a3[1])}"
        rm = (rm + r3) / 2
    else:
        a0, a3 = P(r0, tp), P(r3, tc)
        d = f"M{f2(a0[0])},{f2(a0[1])} L{f2(a3[0])},{f2(a3[1])}"
        rm = (r0 + r3) / 2
    lx, ly = P(rm, tc - 4 / max(rm, 1))
    return d, lx, ly, lab_ang


def text_block(n, color):
    lh = n.fs * LINE_SPACING
    out = []
    y0 = -len(n.lines) * lh / 2 + lh / 2 + 0.34 * n.fs
    for i, segs in enumerate(n.lines):
        spans = "".join(f'<tspan font-style="italic">{esc(t)}</tspan>' if it else f"<tspan>{esc(t)}</tspan>"
                        for t, it in segs)
        out.append(f'<text y="{f2(y0 + i * lh)}" font-size="{f2(n.fs)}" fill="{color}" '
                   f'text-anchor="middle">{spans}</text>')
    return "".join(out)


def tmpl_global(s, g):
    return _clean(safe_format(s, SafeDict(g))).strip(" ·-–")


def render_svg(root, nodes, legend, meas, gvars):
    # ---- bounding box of the tree
    x0 = y0 = float("inf")
    x1 = y1 = float("-inf")
    for n in nodes:
        ang = math.radians(n.angle)
        cw, sw = abs(math.cos(ang)), abs(math.sin(ang))
        hw, hh = (n.w * cw + n.h * sw) / 2, (n.w * sw + n.h * cw) / 2
        x0, x1 = min(x0, n.x - hw), max(x1, n.x + hw)
        y0, y1 = min(y0, n.y - hh), max(y1, n.y + hh)
    pad = 6 + (EDGE_LABEL_FONT_SIZE * 2 if EDGE_LABELS else 0)
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    tree_w, tree_h = x1 - x0, y1 - y0
    # ---- header: title, subtitle, legend
    bgc = "#ffffff" if BACKGROUND == "transparent" else BACKGROUND
    title = tmpl_global(TITLE, gvars) if TITLE else ""
    subtitle = tmpl_global(SUBTITLE, gvars) if SUBTITLE else ""
    footer = tmpl_global(FOOTER, gvars) if FOOTER else ""
    head = []
    y = MARGIN
    min_w = 0
    if title:
        y += TITLE_FONT_SIZE
        head.append(f'<text x="{MARGIN}" y="{f2(y)}" font-size="{TITLE_FONT_SIZE}" fill="{TITLE_COLOR}" '
                    f'font-weight="bold">{esc(title)}</text>')
        min_w = max(min_w, meas.width(title, TITLE_FONT_SIZE) * 1.1)
        y += TITLE_FONT_SIZE * 0.45
    if subtitle:
        y += SUBTITLE_FONT_SIZE
        head.append(f'<text x="{MARGIN}" y="{f2(y)}" font-size="{SUBTITLE_FONT_SIZE}" '
                    f'fill="{mix(TITLE_COLOR, bgc, 0.35)}">{esc(subtitle)}</text>')
        min_w = max(min_w, meas.width(subtitle, SUBTITLE_FONT_SIZE))
        y += SUBTITLE_FONT_SIZE * 0.6
    width = max(tree_w + 2 * MARGIN, min_w + 2 * MARGIN, 400)
    observed_any = any(n.observed for n in nodes)
    if SHOW_LEGEND and (legend or observed_any):
        items = list(legend) + ([("observed", None)] if observed_any else [])
        y += LEGEND_FONT_SIZE * 1.6
        x = MARGIN
        sq = LEGEND_FONT_SIZE * 1.15
        for label, col in items:
            iw = sq + 6 + meas.width(label, LEGEND_FONT_SIZE) + 20
            if x + iw > width - MARGIN and x > MARGIN:
                x = MARGIN
                y += LEGEND_FONT_SIZE * 1.9
            if col is None:
                head.append(f'<rect x="{f2(x)}" y="{f2(y - sq + 2)}" width="{f2(sq)}" height="{f2(sq)}" rx="3" '
                            f'fill="none" stroke="{OBSERVED_BORDER_COLOR}" stroke-width="{OBSERVED_BORDER_WIDTH}"/>')
            else:
                head.append(f'<rect x="{f2(x)}" y="{f2(y - sq + 2)}" width="{f2(sq)}" height="{f2(sq)}" rx="3" '
                            f'fill="{col}" stroke="{box_border(col)}"/>')
            head.append(f'<text x="{f2(x + sq + 6)}" y="{f2(y)}" font-size="{LEGEND_FONT_SIZE}" '
                        f'fill="{TITLE_COLOR}">{esc(label)}</text>')
            x += iw
        y += LEGEND_FONT_SIZE * 0.8
    header_h = y + (MARGIN * 0.5 if head else 0)
    ox = MARGIN - x0 + (width - 2 * MARGIN - tree_w) / 2
    oy = header_h - y0
    height = header_h + tree_h + MARGIN + (FOOTER_FONT_SIZE * 2 if footer else 0)
    # ---- gradients
    defs, grad = [], {}
    if BOX_INNER_GRADIENT and BOX_SHAPE != "none":
        for n in nodes:
            if n.color not in grad:
                gid = f"g{len(grad)}"
                grad[n.color] = gid
                defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                            f'<stop offset="0" stop-color="{lighten(n.color, BOX_INNER_GRADIENT_STRENGTH)}"/>'
                            f'<stop offset="1" stop-color="{darken(n.color, BOX_INNER_GRADIENT_STRENGTH * 0.45)}"/>'
                            f'</linearGradient>')
    # ---- connections
    edges, elabels = [], []
    free = LAYOUT in ("tree", "organic", "hierarchical", "orthogonal")
    TREE_ROOT_LEAVES[0] = max(1, root.n_leaves)

    def emit(d, filled, st):
        op = float(st.get("opacity", 1))
        if filled:
            attrs = f'fill="{st["color"]}" stroke="none"' + (f' fill-opacity="{f2(op)}"' if op < 1 else "")
        else:
            attrs = f'stroke="{st["color"]}" stroke-width="{f2(float(st["width"]))}"'
            if st.get("dash"):
                attrs += f' stroke-dasharray="{st["dash"]}"'
            if op < 1:
                attrs += f' stroke-opacity="{f2(op)}"'
        edges.append(f'<path d="{d}" {attrs}/>')

    if LAYOUT == "tree" and root.children:
        d, filled = tree_trunk(root)
        st = edge_style(root.children[0])
        st["color"] = TREE_BRANCH_COLOR if TREE_BRANCH_COLOR != "auto" else darken(root.color, EDGE_DARKEN)
        st["width"] = tree_branch_width(root)
        st["opacity"], st["dash"] = EDGE_OPACITY, ""
        emit(d, filled, st)
    for n in nodes:
        for c in n.children:
            st = edge_style(c)
            if LAYOUT == "tree":
                if TREE_BRANCH_COLOR != "auto":
                    st["color"] = TREE_BRANCH_COLOR
                if not TREE_TAPER:
                    st["width"] = tree_branch_width(c)
            if free:
                d, filled, lx, ly, la = free_edge_geometry(n, c, st["width"])
            else:
                (d, lx, ly, la), filled = edge_geometry(n, c), False
            emit(d, filled, st)
            if EDGE_LABELS:
                txt = _clean(safe_format(EDGE_LABEL_TEMPLATE, node_fields(c))).strip()
                if txt:
                    elabels.append(f'<text transform="translate({f2(lx)},{f2(ly)}) rotate({f2(la)})" '
                                   f'font-size="{EDGE_LABEL_FONT_SIZE}" fill="{EDGE_LABEL_COLOR}" '
                                   f'text-anchor="middle">{esc(txt)}</text>')
    # ---- boxes
    boxes = []
    for n in nodes:
        fill = f"url(#{grad[n.color]})" if n.color in grad else n.color
        stroke = OBSERVED_BORDER_COLOR if n.observed else box_border(n.color)
        sw = OBSERVED_BORDER_WIDTH if n.observed else BOX_BORDER_WIDTH
        rx = {"rect": 0, "pill": n.h / 2}.get(BOX_SHAPE, BOX_CORNER_RADIUS)
        op = f' opacity="{f2(UNOBSERVED_OPACITY)}"' if n.faded else ""
        tr = f"translate({f2(n.x)},{f2(n.y)})" + (f" rotate({f2(n.angle)})" if abs(n.angle) > 1e-6 else "")
        s = [f'<g class="node" data-id="{esc(n.id)}" data-x="{f2(n.x + ox)}" data-y="{f2(n.y + oy)}" '
             f'transform="{tr}"{op}>']
        if BOX_SHAPE != "none":
            s.append(f'<rect x="{f2(-n.w / 2)}" y="{f2(-n.h / 2)}" width="{f2(n.w)}" height="{f2(n.h)}" '
                     f'rx="{f2(rx)}" fill="{fill}" stroke="{stroke}" stroke-width="{f2(sw)}"/>')
        s.append(text_block(n, text_color_for(n.color)))
        s.append("</g>")
        boxes.append("".join(s))
    bg = "" if BACKGROUND == "transparent" else f'<rect width="100%" height="100%" fill="{BACKGROUND}"/>'
    foot = (f'<text x="{MARGIN}" y="{f2(height - MARGIN * 0.6)}" font-size="{FOOTER_FONT_SIZE}" '
            f'fill="{mix(TITLE_COLOR, bgc, 0.45)}">{esc(footer)}</text>') if footer else ""
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
           f'<svg xmlns="http://www.w3.org/2000/svg" width="{f2(width)}" height="{f2(height)}" '
           f'viewBox="0 0 {f2(width)} {f2(height)}" font-family="{esc(font_stack())}">\n'
           f'<defs>{"".join(defs)}</defs>\n{bg}\n<g id="header">{"".join(head)}</g>\n'
           f'<g id="tree" transform="translate({f2(ox)},{f2(oy)})">\n'
           f'<g id="edges" fill="none" stroke-linecap="round" stroke-linejoin="round">\n'
           + "\n".join(edges) + '\n</g>\n<g id="edge-labels">' + "".join(elabels) + "</g>\n"
           + '<g id="nodes">\n' + "\n".join(boxes) + "\n</g>\n</g>\n" + foot + "\n</svg>\n")
    return svg, width, height


# -----------------------------------------------------------------------------
#  Interactive HTML
# -----------------------------------------------------------------------------

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
__FONTCSS__
html,body{margin:0;height:100%;background:__BG__;font-family:__FONT__;}
#wrap{position:fixed;inset:0;overflow:hidden;cursor:grab;touch-action:none}
#wrap.drag{cursor:grabbing}
#wrap svg{width:100%;height:100%;display:block}
#bar{position:fixed;top:12px;left:12px;z-index:5;display:flex;gap:6px;align-items:center;
 background:rgba(255,255,255,.94);padding:6px 8px;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,.15);font-size:14px}
#bar input{font:inherit;padding:4px 8px;border:1px solid #bbb;border-radius:6px;width:220px}
#bar button{font:inherit;padding:4px 10px;border:1px solid #bbb;border-radius:6px;background:#fff;cursor:pointer}
#hits{color:#555}
#tip{position:fixed;pointer-events:none;z-index:7;max-width:360px;background:rgba(18,18,18,.93);color:#fff;
 padding:7px 10px;border-radius:6px;font-size:13px;line-height:1.35;display:none}
#panel{position:fixed;top:12px;right:12px;max-height:calc(100% - 24px);width:min(360px,90vw);z-index:6;
 background:rgba(255,255,255,.97);border-radius:10px;box-shadow:0 4px 20px rgba(0,0,0,.2);padding:14px 16px;
 overflow:auto;display:none;font-size:14px;line-height:1.4;box-sizing:border-box}
#panel h2{margin:0 0 2px;font-size:20px}
#panel .x{float:right;cursor:pointer;border:none;background:none;font-size:20px}
#panel table{border-collapse:collapse;width:100%;font-size:13px}
#panel td{padding:2px 4px;border-bottom:1px solid #eee;vertical-align:top}
#panel .lin a{color:#2a6f97;cursor:pointer} #panel .muted{color:#666}
.node{cursor:pointer} .node:hover rect{filter:brightness(1.12)}
.node.hit rect{stroke:#e63946!important;stroke-width:4px!important}
</style></head><body>
<div id="wrap">__SVG__</div>
<div id="bar">__SEARCH__<button id="reset" title="Reset view">Reset view</button></div>
<div id="tip"></div><div id="panel"></div>
<script>
const INFO=__INFO__;const LINK=__LINK__;
(function(){
const wrap=document.getElementById('wrap'),svg=wrap.querySelector('svg'),tip=document.getElementById('tip'),panel=document.getElementById('panel');
svg.removeAttribute('width');svg.removeAttribute('height');svg.setAttribute('preserveAspectRatio','xMidYMid meet');
const vb0=svg.getAttribute('viewBox').split(/[ ,]+/).map(Number);let vb=vb0.slice();
const apply=()=>svg.setAttribute('viewBox',vb.join(' '));
function scale(){const r=svg.getBoundingClientRect();return Math.min(r.width/vb[2],r.height/vb[3]);}
function toSvg(cx,cy){const r=svg.getBoundingClientRect(),s=scale(),ox=(r.width-vb[2]*s)/2,oy=(r.height-vb[3]*s)/2;
 return [vb[0]+(cx-r.left-ox)/s,vb[1]+(cy-r.top-oy)/s];}
function zoomAt(cx,cy,k){const [x,y]=toSvg(cx,cy);const nw=vb[2]*k;if(nw<vb0[2]/5000||nw>vb0[2]*20)return;
 vb=[x-(x-vb[0])*k,y-(y-vb[1])*k,vb[2]*k,vb[3]*k];apply();}
wrap.addEventListener('wheel',e=>{e.preventDefault();zoomAt(e.clientX,e.clientY,Math.exp(e.deltaY*(e.deltaMode?0.05:0.0015)));},{passive:false});
let drag=null,moved=false,pts=new Map(),pinch=null;
wrap.addEventListener('pointerdown',e=>{pts.set(e.pointerId,[e.clientX,e.clientY]);
 if(pts.size===2){const p=[...pts.values()];pinch={d:Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1])};drag=null;return;}
 drag={x:e.clientX,y:e.clientY,vb:vb.slice()};moved=false;wrap.classList.add('drag');});
window.addEventListener('pointermove',e=>{if(pts.has(e.pointerId))pts.set(e.pointerId,[e.clientX,e.clientY]);
 if(pinch&&pts.size===2){const p=[...pts.values()],d=Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]);
  zoomAt((p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2,pinch.d/d);pinch.d=d;moved=true;return;}
 if(!drag)return;const s=scale(),dx=(e.clientX-drag.x)/s,dy=(e.clientY-drag.y)/s;
 if(Math.abs(e.clientX-drag.x)+Math.abs(e.clientY-drag.y)>4)moved=true;vb=[drag.vb[0]-dx,drag.vb[1]-dy,vb[2],vb[3]];apply();});
const up=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null;drag=null;wrap.classList.remove('drag');};
window.addEventListener('pointerup',up);window.addEventListener('pointercancel',up);
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function nm(i){const d=INFO[i];return d.it?'<i>'+E(d.n)+'</i>':E(d.n);}
svg.addEventListener('mousemove',e=>{const g=e.target.closest&&e.target.closest('.node');
 if(!g||drag){tip.style.display='none';return;}const d=INFO[g.dataset.id];if(!d)return;
 tip.innerHTML='<b>'+nm(g.dataset.id)+'</b> '+E(d.a||'')+'<br><span style="opacity:.75">'+E(d.r||'')+(d.v?' · '+E(d.v):'')+'</span>'
  +(d.ob?'<br>'+d.ob+' observation'+(d.ob>1?'s':''):'')+(d.sp?' · '+d.sp+' species':'');
 tip.style.display='block';const w=tip.offsetWidth;tip.style.left=Math.min(e.clientX+14,innerWidth-w-8)+'px';tip.style.top=(e.clientY+14)+'px';});
svg.addEventListener('mouseleave',()=>tip.style.display='none');
function show(id){const d=INFO[id];if(!d)return;let lin=[],p=d.p;while(p&&INFO[p]){lin.unshift(p);p=INFO[p].p;}
 let h='<button class="x" title="close">×</button>';
 h+='<div class="lin muted">'+lin.map(i=>'<a data-go="'+E(i)+'">'+nm(i)+'</a>').join(' › ')+'</div>';
 h+='<h2>'+nm(id)+'</h2><div>'+E(d.a||'')+'</div><div class="muted">'+E(d.r||'')+(d.s?' · '+E(d.s):'')+'</div>';
 if(d.v)h+='<p>'+E(d.v)+'</p>';
 h+='<table>';if(d.sp)h+='<tr><td>observed species inside</td><td>'+d.sp+'</td></tr>';
 if(d.ob)h+='<tr><td>observations</td><td>'+d.ob+'</td></tr>';
 for(const k in (d.x||{}))h+='<tr><td>'+E(k)+'</td><td>'+E(d.x[k])+'</td></tr>';h+='</table>';
 if(d.o&&d.o.length){h+='<h3 style="margin:10px 0 4px;font-size:15px">Observations</h3><table>';
  for(const o of d.o){h+='<tr><td>'+E(o[0]||'–')+'</td><td>'+(o[1]!=null?'<a target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat='+o[1]+'&mlon='+o[2]+'#map=13/'+o[1]+'/'+o[2]+'">'+o[1]+', '+o[2]+'</a>':'')+'</td></tr>';}
  h+='</table>';}
 if(LINK&&d.l)h+='<p><a target="_blank" rel="noopener" href="'+E(LINK.replace('{id}',encodeURIComponent(id)))+'">Open in Catalogue of Life ↗</a></p>';
 panel.innerHTML=h;panel.style.display='block';panel.querySelector('.x').onclick=()=>panel.style.display='none';
 panel.querySelectorAll('[data-go]').forEach(a=>a.onclick=()=>{center(a.dataset.go);show(a.dataset.go);});}
svg.addEventListener('click',e=>{if(moved)return;const g=e.target.closest&&e.target.closest('.node');if(g)show(g.dataset.id);});
const nodes=[...svg.querySelectorAll('.node')],byId={};nodes.forEach(g=>byId[g.dataset.id]=g);
function center(id){const g=byId[id];if(!g)return;const x=+g.dataset.x,y=+g.dataset.y;
 const tw=Math.min(vb0[2],Math.max(innerWidth/1.6,vb0[2]/40));if(vb[2]>tw){const k=tw/vb[2];vb[2]*=k;vb[3]*=k;}vb[0]=x-vb[2]/2;vb[1]=y-vb[3]/2;apply();}
document.getElementById('reset').onclick=()=>{vb=vb0.slice();apply();};
const q=document.getElementById('q');let hits=[],hi=0;
if(q){q.addEventListener('input',()=>{const s=q.value.trim().toLowerCase();hits=[];hi=0;
 nodes.forEach(g=>{const d=INFO[g.dataset.id]||{};const m=s.length>1&&((d.n||'').toLowerCase().includes(s)||(d.v||'').toLowerCase().includes(s));
  g.classList.toggle('hit',m);if(m)hits.push(g.dataset.id);});
 document.getElementById('hits').textContent=s.length>1?hits.length+' found (Enter = next)':'';});
 q.addEventListener('keydown',e=>{if(e.key==='Enter'&&hits.length){center(hits[hi%hits.length]);show(hits[hi%hits.length]);hi++;}});}
})();
</script></body></html>
"""


def font_face_css(meas):
    if not (HTML_EMBED_FONT and meas.paths["regular"]):
        return "", font_stack()
    css = []
    for kind, style in (("regular", "normal"), ("italic", "italic")):
        p = meas.paths.get(kind)
        if not p:
            continue
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        mime = {"ttf": "font/ttf", "otf": "font/otf", "woff": "font/woff", "woff2": "font/woff2"}.get(ext, "font/ttf")
        fmt = {"ttf": "truetype", "otf": "opentype"}.get(ext, ext)
        with open(p, "rb") as fh:
            data = base64.b64encode(fh.read()).decode()
        css.append(f"@font-face{{font-family:'LLTreeFont';font-style:{style};"
                   f"src:url(data:{mime};base64,{data}) format('{fmt}');}}")
    return "".join(css), "LLTreeFont, " + font_stack()


def render_html(svg, nodes, meas, has_col_ids):
    css, fam = font_face_css(meas)
    if css:
        svg = svg.replace(f'font-family="{esc(font_stack())}"', f'font-family="{esc(fam)}"', 1)
    italic_from = rank_idx(norm_rank(ITALIC_FROM_RANK))
    info = {}
    for n in nodes:
        ri = rank_idx(n.rank)
        d = {"n": n.name, "r": n.rank if n.rank != "unranked" else ""}
        if n.author:
            d["a"] = n.author
        if n.vern:
            d["v"] = n.vern
        if n.status and n.status != "accepted":
            d["s"] = n.status
        if n.parent is not None:
            d["p"] = n.parent.id
        if italic_from is not None and ri is not None and ri >= italic_from:
            d["it"] = 1
        if n.n_obs:
            d["ob"] = n.n_obs
        if n.n_species:
            d["sp"] = n.n_species
        if n.extra:
            d["x"] = n.extra
        if has_col_ids and n.id != "__root__":
            d["l"] = 1
        if n.obs:
            rows = []
            for o in sorted(n.obs, key=lambda o: (o.date or dt.date.min))[:300]:
                lat = lon = None
                if HTML_SHOW_COORDINATES and o.lat is not None:
                    lat, lon = round(o.lat, HTML_COORDINATE_DECIMALS), round(o.lon, HTML_COORDINATE_DECIMALS)
                rows.append([o.date.isoformat() if o.date else o.date_raw, lat, lon])
            d["o"] = rows
        info[n.id] = d
    search = ('<input id="q" placeholder="Search taxon or common name …"><span id="hits"></span>'
              if HTML_SEARCH_BOX else "")
    page = (HTML_TEMPLATE.replace("__TITLE__", esc(HTML_PAGE_TITLE))
            .replace("__BG__", BACKGROUND if BACKGROUND != "transparent" else "#ffffff")
            .replace("__FONT__", fam).replace("__FONTCSS__", css).replace("__SEARCH__", search)
            .replace("__LINK__", json.dumps(HTML_TAXON_LINK if has_col_ids else "")))
    info_js = json.dumps(info, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = page.replace("__INFO__", info_js)
    return page.replace("__SVG__", svg.split("?>", 1)[-1])


# -----------------------------------------------------------------------------
#  Exports
# -----------------------------------------------------------------------------

def export_raster_or_pdf(fmt, svg, W, H, path):
    try:
        import cairosvg
    except (ImportError, OSError) as e:
        raise ImportError(f"{fmt.upper()} export needs cairosvg:  pip install cairosvg   ({e})")
    data = svg.encode("utf-8")
    directory = os.path.dirname(os.path.abspath(path))
    if fmt == "pdf":
        scale = 1.0
        if PDF_FIT_MAX_PAGE and max(W, H) * 0.75 > 14400:
            scale = 14400 / (max(W, H) * 0.75)
            LOG.warn(f"PDF scaled to {scale:.1%} to stay within the 200-inch page limit "
                     f"(vector - zooming in keeps full quality).")
        check_disk(directory, len(data) * 2, "PDF (estimate)", check_file_limit=False)
        return safe_write(path, cairosvg.svg2pdf(bytestring=data, scale=scale), "PDF")
    scale = RASTER_DPI / 96.0
    limit = MAX_RASTER_MEGAPIXELS * 1e6
    reasons = []
    if W * H * scale * scale > limit:
        reasons.append(f"{W * scale:.0f} x {H * scale:.0f} px = {W * H * scale * scale / 1e6:.0f} megapixels "
                       f"> MAX_RASTER_MEGAPIXELS = {MAX_RASTER_MEGAPIXELS}")
        scale = math.sqrt(limit / (W * H))
    if max(W, H) * scale > 32000:
        reasons.append("more than 32000 px on one side (technical limit of the renderer)")
        scale = min(scale, 32000 / max(W, H))
    if reasons:
        if not AUTO_REDUCE_RASTER:
            raise SafetyStop(f"{'; '.join(reasons)}. Skipped (AUTO_REDUCE_RASTER = False).")
        LOG.warn(f"{fmt.upper()}: {'; '.join(reasons)} -> reduced to {W * scale:.0f} x {H * scale:.0f} px "
                 f"(= {scale * 96:.0f} dpi instead of {RASTER_DPI}).")
    px = W * H * scale * scale
    check_disk(directory, int(px * 4), f"{fmt.upper()} (worst case, uncompressed)", check_file_limit=False)
    if BACKGROUND == "transparent" and fmt in ("png", "tiff"):
        bg = None
    else:
        bg = BACKGROUND if BACKGROUND != "transparent" else "#ffffff"
    png = cairosvg.svg2png(bytestring=data, scale=scale, background_color=bg)
    dpi = max(1, round(scale * 96))
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None        # our own limit above is used instead
    except ImportError:
        if fmt != "png":
            raise ImportError(f"{fmt.upper()} export needs Pillow:  pip install pillow")
        return safe_write(path, png, "PNG")
    im = Image.open(io.BytesIO(png))
    buf = io.BytesIO()
    if fmt == "png":
        im.save(buf, "PNG", dpi=(dpi, dpi))
    elif fmt == "jpg":
        if im.mode in ("RGBA", "LA"):
            base = Image.new("RGB", im.size, bg or "#ffffff")
            base.paste(im, mask=im.split()[-1])
            im = base
        im.convert("RGB").save(buf, "JPEG", quality=JPG_QUALITY, dpi=(dpi, dpi), optimize=True)
    elif fmt == "tiff":
        im.save(buf, "TIFF", compression=None if TIFF_COMPRESSION == "none" else TIFF_COMPRESSION, dpi=(dpi, dpi))
    del im, png
    return safe_write(path, buf.getvalue(), f"{fmt.upper()} ({dpi} dpi)")


def newick(root):
    def q(s):
        s = s.replace(" ", "_")
        return "'" + s.replace("'", "''") + "'" if re.search(r"[(),:;'\[\]]", s) else s
    out = []

    def rec(n):
        if n.children:
            out.append("(")
            for i, c in enumerate(n.children):
                if i:
                    out.append(",")
                rec(c)
            out.append(")")
        out.append(q(n.name))
        if n.parent is not None:
            out.append(f":{n.d - n.parent.d:.4f}")
    rec(root)
    return "".join(out) + ";\n"


# -----------------------------------------------------------------------------
#  Report
# -----------------------------------------------------------------------------

def bar(v, vmax, width=28):
    if vmax <= 0:
        return ""
    full = v / vmax * width
    return "█" * int(full) + ("▌" if full - int(full) >= 0.5 else "")


def haversine(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(min(1.0, h)))


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return out


_CLASS_MEMO = {}


def classification(tax, u):
    if u.id not in _CLASS_MEMO:
        res = {}
        for x in tax.lineage(u):
            res.setdefault(x.rank, x.name)
        _CLASS_MEMO[u.id] = res
    return _CLASS_MEMO[u.id]


def build_report(ctx):
    tax, obs, matches = ctx["tax"], ctx["obs"], ctx.get("matches", {})
    R = []
    A = R.append
    A("# Life List Tree – run report")
    A("")
    A(f"Generated {dt.datetime.now():%Y-%m-%d %H:%M} · Python {platform.python_version()} · "
      f"{platform.system()} · total run time {fmt_secs(time.time() - LOG.t0)}")
    A("")
    if LOG.warnings:
        A(f"**{len(LOG.warnings)} warning(s)** – see the section *Warnings* at the end.")
        A("")
    A("## Settings used")
    A("")
    for k in ("CATALOGUE_PATH", "LIFELIST_PATH", "TREE_SOURCE", "CLADES", "CLADE_LOWEST_RANK", "TREE_ROOT",
              "RANKS_TO_SHOW", "BRANCH_LENGTH_MODE", "STYLE_PRESET", "LAYOUT", "ORIENTATION", "COLOR_MODE", "EDGE_SHAPE",
              "EXPORT_FORMATS"):
        A(f"- `{k}` = `{globals()[k]}`")
    A("")
    if tax:
        m = tax.meta
        n_acc, n_syn, n_v = ctx.get("col_counts", (0, 0, 0))
        A("## Catalogue of Life")
        A("")
        A(f"- Dataset: **{m.get('col_title', '')}** {m.get('col_version', '')}"
          + (f" (issued {m['col_issued']})" if m.get("col_issued") else ""))
        if m.get("col_doi"):
            A(f"- DOI: {m['col_doi']}")
        A(f"- Format: `{m.get('format')}` · download size {fmt_bytes(os.path.getsize(CATALOGUE_PATH))}")
        A(f"- Cache: `{tax.db}` ({fmt_bytes(os.path.getsize(tax.db))}), built {m.get('built')}"
          + (" **– built during this run**" if ctx.get("built_now") else ""))
        A(f"- Indexed: {n_acc:,} accepted taxa · {n_syn:,} synonyms · {n_v:,} vernacular names")
        A("")
    if ctx.get("lifelist_info"):
        li = ctx["lifelist_info"]
        A("## Life list input")
        A("")
        A(f"- File: `{LIFELIST_PATH}` · separator detected: `{repr(li['delim'])}`")
        A(f"- Data lines: {li['n_lines']:,} · observations read: {len(obs):,} · distinct names: "
          f"{len({o.raw_name for o in obs}):,}")
        for prob, items in li["problems"].items():
            A(f"- **{prob}**: {len(items)}")
            for it in items[:40]:
                A(f"    - {it}")
            if len(items) > 40:
                A(f"    - … and {len(items) - 40} more")
        A(f"- Observations without a date: {sum(1 for o in obs if not o.date)} · "
          f"without coordinates: {sum(1 for o in obs if o.lat is None)}")
        notes = [o for o in obs if o.note]
        if notes:
            A(f"- Notes on {len(notes)} row(s):")
            for o in notes[:40]:
                A(f"    - line {o.line}: `{o.orig}` – {o.note}")
        A("")
    if matches:
        A("## Name matching")
        A("")
        kinds = Counter(m.kind for m in matches.values())
        labels = OrderedDict([("exact", "exact match"), ("synonym", "synonym → accepted name"),
                              ("fuzzy", "spelling corrected (fuzzy)"), ("genus", "species not found → genus used"),
                              ("unmatched", "**NOT FOUND**")])
        R.extend(md_table(["result", "distinct names"], [(v, kinds.get(k, 0)) for k, v in labels.items()]))
        A("")
        lines_of = defaultdict(list)
        for o in obs:
            lines_of[o.raw_name].append(o.line)

        def lines(q):
            ls = lines_of.get(q, [])
            return ", ".join(map(str, ls[:8])) + (" …" if len(ls) > 8 else "")
        um = [m for m in matches.values() if m.kind == "unmatched"]
        if um:
            A(f"### Not found ({len(um)})")
            A("")
            R.extend(md_table(["your name", "csv line(s)", "suggestions (similarity)"],
                              [(f"`{m.query}`", lines(m.query),
                                ", ".join(f"*{s}* ({r:.2f})" for s, r in m.suggestions) or "–") for m in um]))
            A("")
            A("Correct the spelling in your CSV, or set `AUTO_ACCEPT_FUZZY = True`.")
            A("")
        for kind, title in (("synonym", "Synonyms resolved"), ("fuzzy", "Spelling corrected automatically"),
                            ("genus", "Attached to the genus only")):
            ms = [m for m in matches.values() if m.kind == kind]
            if ms:
                A(f"### {title} ({len(ms)})")
                A("")
                R.extend(md_table(["your name", "used in tree", "rank", "csv line(s)", "did you mean?"],
                                  [(f"`{m.query}`", f"*{m.usage.name}* {m.usage.author}"
                                    + (f" (via synonym *{m.via.name}* {m.via.author})" if m.via else "")
                                    + (f" – similarity {m.score}" if m.score else ""), m.usage.rank, lines(m.query),
                                    ", ".join(f"*{s}* ({r:.2f})" for s, r in m.suggestions) if kind == "genus" else "")
                                   for m in ms]))
                A("")
        amb = [m for m in matches.values() if m.alternatives]
        if amb:
            A(f"### Ambiguous names / homonyms – please check ({len(amb)})")
            A("")
            rows = []
            for m in amb:
                k_ch = classification(tax, m.usage).get("kingdom", "?")
                alts = "; ".join(f"{a.name} {a.author} [{a.rank}, {classification(tax, a).get('kingdom', '?')}]"
                                 for a in m.alternatives[:4])
                rows.append((f"`{m.query}`", f"{m.usage.name} {m.usage.author} [{m.usage.rank}, {k_ch}]", alts))
            R.extend(md_table(["your name", "chosen", "other candidates"], rows))
            A("")
            A("Write the author behind the name in your CSV (e.g. `Morus L.` or `Morus Vieillot`) to pick "
              "one explicitly, or change `HOMONYM_PREFERENCE`.")
            A("")
    if ctx.get("tree_stats"):
        A("## Tree")
        A("")
        for k, v in ctx["tree_stats"].items():
            if k == "raw leaf depth":
                A(f"- Depth of the end boxes in the full CoL classification: min {v[0]}, max {v[1]}, "
                  f"mean {v[2]:.1f} levels (this unevenness is what `BRANCH_LENGTH_MODE` compensates)")
            else:
                A(f"- {k}: {v:,}" if isinstance(v, int) else f"- {k}: {v}")
        if ctx.get("layout"):
            lay = ctx["layout"]
            A(f"- Branch-length mode `{BRANCH_LENGTH_MODE}`: {lay['S']:.1f} px per length unit"
              + (f", inner radius {lay['R0']:.0f} px" if lay.get("alpha") else ""))
            A(f"- Canvas: {ctx['W']:.0f} × {ctx['H']:.0f} px")
            A("- Text widths: " + (f"measured with `{ctx['font']}`" if ctx.get("font")
                                   else "estimated (font not found – install it or change `FONT`)"))
        if ctx.get("nodes"):
            A("")
            rc = Counter(n.rank for n in ctx["nodes"])
            R.extend(md_table(["rank", "boxes"], sorted(rc.items(), key=lambda kv: RANK_INDEX.get(kv[0], 10 ** 6))))
        A("")
    matched = [o for o in obs if o.match is not None and o.match.usage is not None]
    if matched and tax:
        A("## Your observations – statistics")
        A("")
        taxa = {}
        for o in matched:
            taxa.setdefault(o.match.usage.id, o.match.usage)
        species = {k for k, u in taxa.items() if is_species_or_below(u.rank)}
        dates = sorted(o.date for o in matched if o.date)
        A(f"- Observations matched: **{len(matched):,}** of {len(obs):,}")
        A(f"- Distinct taxa: **{len(taxa):,}**, of these at species level or below: **{len(species):,}**")
        fam = {classification(tax, u).get("family") for u in taxa.values()} - {None}
        gen = {classification(tax, u).get("genus") for u in taxa.values()} - {None}
        A(f"- Distinct families: {len(fam):,} · distinct genera: {len(gen):,}")
        if dates:
            A(f"- First observation: {dates[0]} · latest: {dates[-1]} · span {(dates[-1] - dates[0]).days:,} days")
        A("")
        for rank in ("kingdom", "phylum", "class", "order", "family"):
            cnt = Counter(classification(tax, u).get(rank, "(none)") for u in taxa.values())
            top = cnt.most_common(15)
            A(f"### Taxa per {rank}")
            A("")
            R.extend(md_table([rank, "taxa", ""], [(k, v, bar(v, top[0][1])) for k, v in top]))
            if len(cnt) > 15:
                A(f"| … {len(cnt) - 15} more | | |")
            A("")
        per_taxon = Counter(o.match.usage.id for o in matched)
        top = per_taxon.most_common(15)
        A("### Most observed taxa")
        A("")
        R.extend(md_table(["taxon", "observations", ""], [(f"*{taxa[k].name}*", v, bar(v, top[0][1])) for k, v in top]))
        A("")
        if dates:
            first_seen = {}
            for o in sorted((o for o in matched if o.date), key=lambda o: o.date):
                first_seen.setdefault(o.match.usage.id, o.date)
            per_year = Counter(o.date.year for o in matched if o.date)
            new_year = Counter(d.year for d in first_seen.values())
            A("### Per year")
            A("")
            cum, rows = 0, []
            vmax = max(new_year.values())
            for y in sorted(per_year):
                cum += new_year.get(y, 0)
                rows.append((y, per_year[y], new_year.get(y, 0), cum, bar(new_year.get(y, 0), vmax)))
            R.extend(md_table(["year", "observations", "new taxa", "life list total", ""], rows))
            A("")
            months = Counter(o.date.month for o in matched if o.date)
            vmax = max(months.values())
            A("### Per month (all years)")
            A("")
            R.extend(md_table(["month", "observations", ""],
                              [(dt.date(2000, mo, 1).strftime("%b"), months.get(mo, 0), bar(months.get(mo, 0), vmax))
                               for mo in range(1, 13)]))
            A("")
            wd = Counter(o.date.strftime("%A") for o in matched if o.date)
            A("- Busiest weekday: " + ", ".join(f"{k} ({v})" for k, v in wd.most_common(3)))
            A("- Best days (most new taxa): " + ", ".join(f"{d} ({n})" for d, n in
                                                         Counter(first_seen.values()).most_common(5)))
            A("")
        geo = [(o.lat, o.lon) for o in matched if o.lat is not None]
        if geo:
            lat, lon = [g[0] for g in geo], [g[1] for g in geo]
            c = (statistics.mean(lat), statistics.mean(lon))
            far = max(geo, key=lambda g: haversine(c, g))
            A("### Geography")
            A("")
            A(f"- Observations with coordinates: {len(geo):,}")
            A(f"- Bounding box: lat {min(lat):.4f} … {max(lat):.4f}, lon {min(lon):.4f} … {max(lon):.4f}")
            A(f"- Centre of all observations: {c[0]:.4f}, {c[1]:.4f} · farthest observation "
              f"{haversine(c, far):,.1f} km from it")
            cells = Counter((round(g[0], 1), round(g[1], 1)) for g in geo)
            A("- Busiest ~10 km cells: " + ", ".join(f"{k[0]}, {k[1]} ({v} obs.)" for k, v in cells.most_common(5)))
            A("")
        years = sorted(((description_year(u.author, u.extra), u) for u in taxa.values()
                        if description_year(u.author, u.extra)), key=lambda x: x[0])
        if years:
            A("### When were your taxa described?")
            A("")
            A(f"- Median year of description: {statistics.median(y for y, _ in years):.0f}")
            A("- Oldest: " + "; ".join(f"*{u.name}* {u.author}" for _, u in years[:5]))
            A("- Most recent: " + "; ".join(f"*{u.name}* {u.author}" for _, u in years[-5:][::-1]))
            A("")
            cent = Counter(f"{y // 100 * 100}s" for y, _ in years)
            vmax = max(cent.values())
            R.extend(md_table(["century", "taxa", ""], [(k, v, bar(v, vmax)) for k, v in sorted(cent.items())]))
            A("")
            auth = Counter()
            for u in taxa.values():
                a = u.author or ""
                mm = re.match(r"\(([^)]*)\)", a)
                a = mm.group(1) if mm else a
                a = re.sub(r",?\s*\b(1[5-9]\d\d|20\d\d)\b", "", a).strip(" ,")
                if a:
                    auth[a] += 1
            if auth:
                A("- Most frequent original describers: " + ", ".join(f"{a} ({n})" for a, n in auth.most_common(10)))
                A("")
        env, ext = Counter(), 0
        for u in taxa.values():
            for e in (u.extra.get("environment") or "").split(","):
                if e.strip():
                    env[e.strip()] += 1
            if str(u.extra.get("extinct", "")).lower() in ("true", "1", "yes"):
                ext += 1
        if env:
            A("- Environments (from CoL): " + ", ".join(f"{k} {v}" for k, v in env.most_common()))
        if ext:
            A(f"- Extinct taxa in your list: {ext}")
        A("")
    A("## Output files")
    A("")
    for p, n, what in LOG.outputs:
        A(f"- `{p}` – {what}, {fmt_bytes(n)}")
    for f_, why in LOG.skipped:
        A(f"- **{f_} skipped**: {why}")
    A("")
    if LOG.warnings:
        A("## Warnings")
        A("")
        for w in LOG.warnings:
            A(f"- {w}")
        A("")
    if LOG.timings:
        A("## Timings")
        A("")
        for k, v in LOG.timings.items():
            A(f"- {k}: {fmt_secs(v)}")
        A("")
    A("---")
    A("Taxonomic data: Catalogue of Life (https://www.catalogueoflife.org). Please cite the checklist "
      "version you used when you publish the tree.")
    return "\n".join(R) + "\n"


def matched_csv(tax, obs):
    buf = io.StringIO()
    w = csv.writer(buf)
    ranks = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]
    w.writerow(["csv_line", "input_name", "date", "latitude", "longitude", "match", "scientific_name",
                "authorship", "rank", "status", "col_id", "via_synonym", "vernacular"] + ranks + ["note"])
    for o in obs:
        m = o.match
        u = m.usage if m else None
        cl = classification(tax, u) if u else {}
        w.writerow([o.line, o.orig, o.date.isoformat() if o.date else o.date_raw,
                    "" if o.lat is None else o.lat, "" if o.lon is None else o.lon,
                    m.kind if m else "", u.name if u else "", u.author if u else "", u.rank if u else "",
                    u.status if u else "", u.id if u else "",
                    f"{m.via.name} {m.via.author}".strip() if (m and m.via) else "",
                    tax.vernacular(u.id) if u else ""] + [cl.get(r, "") for r in ranks] + [o.note])
    return buf.getvalue()


# -----------------------------------------------------------------------------
#  Main program
# -----------------------------------------------------------------------------

def _resolve_paths():
    """Relative paths are relative to the folder this script is in."""
    base = os.path.dirname(os.path.abspath(__file__))
    g = globals()
    for k in ("CATALOGUE_PATH", "LIFELIST_PATH", "OUTPUT_DIR", "CACHE_DIR", "FONT_FILE", "FONT_FILE_ITALIC"):
        v = g[k]
        if v and v != "auto":
            v = os.path.expanduser(v)
            g[k] = v if os.path.isabs(v) else os.path.join(base, v)


def main():
    force = "--rebuild-cache" in sys.argv[1:]
    _resolve_paths()
    print("Life List Tree\n==============")
    apply_preset()
    ctx = {"tax": None, "obs": [], "matches": {}}
    code = 0
    try:
        if not os.path.exists(CATALOGUE_PATH):
            raise SafetyStop(f"CATALOGUE_PATH not found: {CATALOGUE_PATH}")
        LOG.step("1/6  Catalogue of Life")
        t = time.time()
        tax, built = open_cache(force)
        ctx.update(tax=tax, built_now=built, col_counts=tax.counts())
        LOG.info("{:,} accepted taxa, {:,} synonyms, {:,} vernacular names".format(*ctx["col_counts"]))
        LOG.timer("open catalogue", t)

        LOG.step("2/6  Life list")
        obs = []
        if LIFELIST_PATH:
            if not os.path.exists(LIFELIST_PATH):
                raise SafetyStop(f"LIFELIST_PATH not found: {LIFELIST_PATH}  (set it to \"\" to draw a clade only)")
            obs, problems, delim, n_lines = read_lifelist(LIFELIST_PATH)
            ctx["lifelist_info"] = {"problems": problems, "delim": delim, "n_lines": n_lines}
            LOG.info(f"{len(obs):,} observations read")
            for k, v in problems.items():
                LOG.warn(f"{len(v)} row(s) with {k} (details in the report)")
        elif TREE_SOURCE == "lifelist":
            raise SafetyStop("TREE_SOURCE = 'lifelist' but LIFELIST_PATH is empty.")
        else:
            LOG.info("no life list (clade only)")
        ctx["obs"] = obs

        LOG.step("3/6  Matching names")
        t = time.time()
        matcher = Matcher(tax)
        for i, o in enumerate(obs):
            o.match = matcher.match(o.raw_name)
            ctx["matches"][o.match.query] = o.match
            if (i + 1) % 500 == 0:
                print(f"\r   ... {i + 1:,} / {len(obs):,}", end="", flush=True)
        if len(obs) >= 500:
            print()
        kinds = Counter(m.kind for m in ctx["matches"].values())
        LOG.info(", ".join(f"{k}: {v}" for k, v in kinds.items()) or "nothing to match")
        if kinds.get("unmatched"):
            LOG.warn(f"{kinds['unmatched']} name(s) not found in the Catalogue of Life (see report)")
        LOG.timer("name matching", t)

        LOG.step("4/6  Building the tree")
        t = time.time()
        tb = TreeBuilder(tax, matcher)
        root, nodes = tb.build(obs)
        ctx.update(tree_stats=tb.stats, nodes=nodes)
        LOG.info(f"{len(nodes):,} boxes, {tb.stats['end boxes (leaves)']:,} end boxes, root: {root.name}")
        LOG.timer("tree building", t)

        LOG.step("5/6  Layout and drawing")
        t = time.time()
        meas = Measurer()
        ctx["font"] = meas.paths["regular"] if meas.exact else None
        if meas.exact:
            LOG.info(f"font: {FONT} ({meas.paths['regular']})")
        lay = layout(root, nodes, meas)
        legend = assign_colors(root, nodes)
        dates = sorted(o.date for n in nodes for o in n.obs if o.date)
        gvars = {"n_species": f"{len({n.species_key for n in nodes if n.species_key}):,}",
                 "n_taxa": f"{sum(1 for n in nodes if n.observed):,}",
                 "n_obs": f"{sum(len(n.obs) for n in nodes):,}", "n_nodes": f"{len(nodes):,}",
                 "first_date": dates[0].isoformat() if dates else "",
                 "last_date": dates[-1].isoformat() if dates else "",
                 "col_title": tax.meta.get("col_title", "Catalogue of Life"),
                 "col_version": tax.meta.get("col_version", ""), "today": dt.date.today().isoformat()}
        svg, W, H = render_svg(root, nodes, legend, meas, gvars)
        ctx.update(layout=lay, W=W, H=H)
        LOG.info(f"canvas {W:,.0f} x {H:,.0f} px, SVG {fmt_bytes(len(svg.encode()))}")
        LOG.timer("layout and drawing", t)

        LOG.step("6/6  Export")
        t = time.time()
        base = os.path.join(OUTPUT_DIR, OUTPUT_BASENAME)
        for fmt in [f.lower().lstrip(".") for f in EXPORT_FORMATS]:
            fmt = {"jpeg": "jpg", "tif": "tiff", "htm": "html"}.get(fmt, fmt)
            try:
                if fmt == "svg":
                    safe_write(base + ".svg", svg, "SVG")
                elif fmt == "html":
                    has_ids = tax.fmt != "texttree" and bool(HTML_TAXON_LINK)
                    safe_write(base + ".html", render_html(svg, nodes, meas, has_ids), "HTML (interactive)")
                elif fmt in ("png", "jpg", "tiff", "pdf"):
                    export_raster_or_pdf(fmt, svg, W, H, base + "." + fmt)
                else:
                    raise ValueError(f"unknown format '{fmt}' in EXPORT_FORMATS")
            except (SafetyStop, ImportError, ValueError, MemoryError) as e:
                LOG.skipped.append((fmt, str(e)))
                LOG.warn(f"{fmt.upper()} skipped: {e}")
        for flag, fname, maker, what in ((WRITE_NEWICK, base + ".nwk", lambda: newick(root), "Newick tree"),
                                         (WRITE_MATCHED_CSV and obs, base + "_lifelist_matched.csv",
                                          lambda: matched_csv(tax, obs), "Matched life list (CSV)")):
            if flag:
                try:
                    safe_write(fname, maker(), what)
                except SafetyStop as e:
                    LOG.skipped.append((what, str(e)))
                    LOG.warn(str(e))
        LOG.timer("export", t)
    except SafetyStop as e:
        LOG.warn(f"STOPPED: {e}")
        code = 1
    except KeyboardInterrupt:
        LOG.warn("Interrupted by user.")
        code = 130
    if WRITE_REPORT:
        try:
            safe_write(os.path.join(OUTPUT_DIR, OUTPUT_BASENAME + "_report.md"), build_report(ctx), "Report")
        except SafetyStop as e:
            print(f"   report not written: {e}")
    print(f"\nDone in {fmt_secs(time.time() - LOG.t0)}"
          + (f" with {len(LOG.warnings)} warning(s) - see the report." if LOG.warnings else "."))
    return code


if __name__ == "__main__":
    sys.exit(main())
