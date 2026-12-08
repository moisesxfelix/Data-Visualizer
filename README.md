# Data Visualizer

Data visualizer is a small, little application for exploring and cleaning data. The data is entered as a CSV file.

## Features

### Data Loading

The data is loaded from the `datasets/` folder. The user is able to choose one of the `.csv` files from that directory to use.

The dataset is loaded in the table below the input selection control. The user is able to sort the columns from descending or asecnding order. The sorting works with both numbers (integers and floats) or strings.

Missing numbers are shown as `N/A`.

### Cleaning Tools

- **Count Missing** reports the total number of missing values.
- **Fill Median** replaces missing values in a numeric column with its median.
- **Fill Mode** replaces missing values with the column's most common value.
- **Drop Excess NA** removes columns that are more than 50% empty.
- **Remove Duplicates** drops duplicate rows.

### Visualizations

You're also able to show visualizations on the data. You can choose your chart time, then pick your variables. After that, click the "Genera Graph" button to render the graph.

| Chart | X variable | Y variable |
| --- | --- | --- |
| Histogram | Numeric column | — |
| Box Plot | Numeric column | — |
| Scatterplot | Numeric column | Numeric column |
| Line Graph | Any column | Numeric column |
| Bar Chart | Any column | Numeric column |

- Histograms use one bin per integer when the range is small, and ten bins otherwise.
- Line and bar charts group repeated X values and plot the average Y value for each group.
- Rows with missing values in the chosen columns are skipped automatically.
- Variable dropdowns update to only offer columns that make sense for the selected chart.

## Requirements

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

## Getting started

### With uv (recommended)

```bash
git clone https://github.com/moisesxfelix/Data-Visualizer
cd Data-Visualizer
uv run ./main.py
```

`uv` reads `pyproject.toml`, creates a virtual environment, and installs the dependencies automatically.

### With pip

```bash
git clone https://github.com/moisesxfelix/Data-Visualizer
cd Data-Visualizer
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
pip install matplotlib pandas pyside6
python main.py
```

## Known limitations

- Data changes are not saved back to disk.
- Dates are loaded as plain text instead of the Pandas datatype.
- Box plots do not support grouping by a category.
- Very large CSV cause the preview table to lag.
