# Cyber Squad — fictional research dataset

The CSV and JSON artifacts are synthetic academic examples for SIH problem statement 26189. They include fictional cases, people, organizations, locations, communications, transactions, events and evidence; `graph_data.json` represents derived graph data. `generate_dataset.py` uses a fixed random seed and Python's standard library to generate a new `data/` folder relative to the current working directory.

For a repeat run, choose a disposable empty directory and invoke the generator by its absolute path. Do not overwrite the tracked dataset or use real personal or investigation records. Generated data is not ground truth for real people. These artifacts belong to the original research prototype; the [integrated demo](../local_demo/README.md) initializes its own SQLite synthetic sample.
