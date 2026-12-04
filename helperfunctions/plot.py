import matplotlib.pyplot as plt
import helperfunctions.data as data
from matplotlib.figure import Figure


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

# Suggested implementations for remaining visualization functions:
#
# All functions should return a Matplotlib Figure object.
# Do not use plt.show(), since the GUI will display the figure.
# The data parameter is a Pandas DataFrame.
# Column parameters are strings containing column names.


# TODO: Line Graph
# def line_graph(data, x_column, y_column):
#     X-axis: selected column
#     Y-axis: numerical column
#     Return: fig


# TODO: Scatterplot
# def scatterplot(data, x_column, y_column):
#     X-axis: numerical column
#     Y-axis: numerical column
#     Return: fig


# TODO: Bar Chart
# def bar_chart(data, x_column, y_column):
#     X-axis: selected column
#     Y-axis: numerical column
#     Return: fig


# TODO: Box Plot
# def box_plot(data, column):
#     Column: numerical column
#     Return: fig