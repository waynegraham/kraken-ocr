# Kraken Service

```bash
docker compose build kraken-cpu
```

## List available models

```bash
docker compose run --rm kraken-cpu list
```

## Download a model (e.g. Printed Arabic-Script Base Model Trained on the OpenITI Corpus)

```bash
docker compose run --rm kraken-cpu get 10.5281/zenodo.7050270
```

## OCR a single image (auto binarize + segment + OCR)

```bash
docker compose run --rm kraken-cpu \
  -i data/page.tif out/page.txt binarize segment ocr
```

## OCR a multi-page PDF directly (produces per-page outputs)

```bash
docker compose run --rm kraken-cpu \
  -i data/book.pdf out/book.txt segment -bl ocr
```

## Batch over many images inside the container (Kraken’s internal globber)

```bash
docker compose run --rm kraken-cpu \
  -I 'data/*.png' -o .ocr.txt segment -bl ocr
```
