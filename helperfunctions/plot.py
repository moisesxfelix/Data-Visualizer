import matplotlib.pyplot as plt
import helperfunctions.data as data
from matplotlib.figure import Figure
from pandas.api.types import is_numeric_dtype

THEMES = {
    'Default': 'default',
    'Dark': 'dark_background',
    'GGPlot': 'ggplot',
    'Grayscale': 'grayscale',
    'Colorblind': 'tableau-colorblind10',
}

def histogram(data, column):
    fig = Figure()
    ax = fig.add_subplot(111)

    # Remove missing values.
    values = data[column].dropna()

    # Check if the selected column contains data.
    if values.empty:
        raise ValueError('The selected column has no data.')

    # Get the minimum and maximum values.
    min_value = values.min()
    max_value = values.max()

    # Use individual bins for small ranges of whole numbers.
    if (values % 1 == 0).all() and max_value - min_value <= 60:

        bins = [
            i - 0.5
            for i in range(int(min_value), int(max_value) + 2)
        ]

        ax.hist(
            values,
            bins=bins,
            edgecolor='black',
            rwidth=0.9
        )

        ax.set_xticks(
            range(int(min_value), int(max_value) + 1)
        )

        ax.tick_params(axis='x', labelrotation=45)

    else:
        # Use regular histogram bins for other numerical data.
        ax.hist(values, bins=10, edgecolor='black')

    # Add graph labels.
    ax.set_title(f'Histogram of {column}')
    ax.set_xlabel(column)
    ax.set_ylabel('Frequency')

    fig.tight_layout()

    return fig


def _validate_columns(data, columns):
    """validate that the dataframe and columns are available."""
    if data is None or data.empty:
        raise ValueError('The dataset is empty.')

    missing = [column for column in columns if column not in data.columns]
    if missing:
        raise ValueError(f'Column not found: {", ".join(missing)}')


def line_graph(data, x_column, y_column):
    """create a line graph using the average y value for each x value."""
    _validate_columns(data, [x_column, y_column])

    values = data[[x_column, y_column]].dropna()

    if values.empty:
        raise ValueError('The selected columns have unusable data.')

    # group repeated x values and calculate the avg y value
    grouped_values = (
        values.groupby(x_column, sort=False)[y_column]
        .mean()
    )

    # Sort numeric x values, ex. hours
    if is_numeric_dtype(values[x_column]):
        grouped_values = grouped_values.sort_index()

    fig = Figure()
    ax = fig.add_subplot(111)

    ax.plot(
        grouped_values.index,
        grouped_values.values,
        marker='o'
    )

    ax.set_title(f'{y_column} by {x_column}')
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    ax.tick_params(axis='x', labelrotation=45)

    fig.tight_layout()

    return fig

def scatterplot(data, x_column, y_column):
    """create a scatterplot using two numerical columns."""
    _validate_columns(data, [x_column, y_column])
    values = data[[x_column, y_column]].dropna()

    if values.empty:
        raise ValueError('The selected columns have unusable data.')

    fig = Figure()
    ax = fig.add_subplot(111)
    ax.scatter(values[x_column], values[y_column], alpha=0.7)
    ax.set_title(f'{y_column} vs. {x_column}')
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    fig.tight_layout()
    return fig

def bar_chart(data, x_column, y_column):
    """create a bar chart of the mean y value for each x category."""
    _validate_columns(data, [x_column, y_column])
    values = data[[x_column, y_column]].dropna()

    if values.empty:
        raise ValueError('The selected columns have unusable data.')

    grouped_values = values.groupby(x_column, sort=False)[y_column].mean()

    fig = Figure()
    ax = fig.add_subplot(111)
    ax.bar(grouped_values.index.astype(str), grouped_values.values)
    ax.set_title(f'Average {y_column} by {x_column}')
    ax.set_xlabel(x_column)
    ax.set_ylabel(f'Average {y_column}')
    ax.tick_params(axis='x', labelrotation=45)
    fig.tight_layout()
    return fig

def box_plot(data, column):
    """create a box plot for a numerical column."""
    _validate_columns(data, [column])
    values = data[column].dropna()

    if values.empty:
        raise ValueError('The selected column has unusable data.')

    fig = Figure()
    ax = fig.add_subplot(111)
    ax.boxplot(values)
    ax.set_title(f'Box Plot of {column}')
    ax.set_ylabel(column)
    ax.set_xticks([1])
    ax.set_xticklabels([column])
    fig.tight_layout()
    return fig

def set_theme(theme):
    """set the theme for the matplotlib plots."""
    plt.style.use(THEMES.get(theme, 'default'))