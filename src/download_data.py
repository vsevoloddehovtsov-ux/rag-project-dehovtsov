from pathlib import Path
import kagglehub
from prepare_data import main

data = Path(__file__).resolve().parents[1] / "data"
data.mkdir(exist_ok=True)
name = "arxiv-metadata-oai-snapshot.json"

if not (data / name).exists():
    kagglehub.dataset_download(
        "Cornell-University/arxiv",
        path=name,
        output_dir=str(data)
    )

main()
