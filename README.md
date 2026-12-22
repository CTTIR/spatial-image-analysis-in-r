# Spatial Image Analysis in R

<p align="center">
  <a href="https://cttir.github.io/spatial-image-analysis-in-r/"><img src="images/cover-web.png" alt="Spatial Image Analysis in R cover" width="184"></a>
</p>

*Segmentation, Neighbourhoods and Spatial Variation*

[Read online](https://cttir.github.io/spatial-image-analysis-in-r/) · [PDF](https://cttir.github.io/spatial-image-analysis-in-r/spatial-image-analysis-in-r.pdf) · [EPUB](https://cttir.github.io/spatial-image-analysis-in-r/spatial-image-analysis-in-r.epub) · [All CTTIR books](https://cttir.github.io/website/books/)

An image contains five objects, four of which form a connected group. How many neighbours does an object have on average? Exclusion of the isolated object has no effect on the edge list. It does, however, alter the denominator of the mean.

The first part follows an object from a line of pixels to an entry in the combined table of an image. The second part examines the classification of an object, the definition of its neighbourhood and the comparison of independently sampled images. The PhenoLoom examples retain the connection between the image, the object table and the graph.

The third part follows public imaging mass cytometry data through registration, segmentation, transfer to Seurat and a comparison of spatial neighbourhoods. Its final example uses simulated specimens to separate the number of people from the number of fields.

## Chapters

1. [The boundary between two objects](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-01-the-boundary-between-two-objects.html)
2. [Merging and splitting objects](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-02-merging-and-splitting-objects.html)
3. [Keeping track of the same object across tiles](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-03-keeping-track-of-the-same-object-across-tiles.html)
4. [Denominators for a positive signal](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-04-denominators-for-a-positive-signal.html)
5. [The denominator of the mean degree](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-05-the-denominator-of-the-mean-degree.html)
6. [Comparing independent images](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-06-comparing-independent-images.html)
7. [Aligning channels before correcting spillover](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-07-multiplex-channel-shift.html)
8. [Carrying object labels from masks into a table](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-08-mask-label-table.html)
9. [Moving protein measurements into Seurat](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-09-seurat-protein-assay.html)
10. [Comparing a feature graph with marker calls](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-10-seurat-graph-marker-calls.html)
11. [Measuring neighbourhoods within a single field](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-11-spatial-neighbour-null.html)
12. [Comparing specimens with unequal numbers of fields](https://cttir.github.io/spatial-image-analysis-in-r/sec-ch-12-field-specimen-comparison.html)

## Reproduction

Use the [laboratory guide](00-laboratory.Rmd) and the [recorded versions](labs/versions.csv) to rerun an example. Each directory in [labs](labs) contains an independent calculation and a package example. The 284 related tutorials are listed in [the index](labs/tutorials.csv).

To render the book, run `python3 scripts/render.py` from the root with R, bookdown, bslib, downlit, xml2, Pandoc, XeLaTeX, DejaVu Sans Mono, Python, lxml and pypdf installed. The published edition is under `docs/`. Keep this directory when rebuilding. The renderer verifies any approved chapter images against the review record, checks the published text and adds the images to the online edition only. Run `python3 scripts/validate.py` to check the published files without sending requests.

## Licence

R. Heller, 2026. [Prose, CC BY 4.0](LICENSE) · [Code, MIT](LICENSE-CODE.md). The package examples are adapted from [CTTIR tutorials](https://cttir.github.io/tutorials/).
