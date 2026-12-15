import os
import signal
import sys
import pandas as pd
from PySide6.QtWidgets import (QApplication, QLineEdit, QComboBox,
                               QPushButton, QVBoxLayout, QHBoxLayout,
                               QLabel, QWidget,
                               QTableWidget, QTableWidgetItem,
                               QFileDialog, QAbstractItemView, QMessageBox)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Slot
from PySide6.QtCore import Qt
from io import BytesIO
from PySide6.QtCore import QTimer
from __feature__ import snake_case, true_property

import helperfunctions.plot as plot
import helperfunctions.data as data

my_app = QApplication([])

# Sort numbers (not text). See https://stackoverflow.com/questions/48496311/how-to-customize-sorting-behaviour-in-qtablewidget.
class SortableItem(QTableWidgetItem):
    # This is called when a colum is sorted. This makes sure
    # that sorting works for both numbers and text.
    def __lt__(self, other):
        try:
            return float(self.text()) < float(other.text())
        except ValueError:
            return self.text() < other.text()


class MyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Store the currently selected dataset.
        self.df = None

        # Title stuff.
        self.window_title = 'Data Visualizer'

        # Select dataset.
        self.dataset_box = QLineEdit()
        self.dataset_box.text = 'Select A Dataset...'
        self.dataset_box.read_only = True

        # This opens a file picker.
        select_button = QPushButton('Select')
        select_button.clicked.connect(self.selectDataset)

        top_row = QHBoxLayout()
        top_row.add_widget(self.dataset_box, 1)
        top_row.add_widget(select_button)

        # Data processing controls. This lists the dataset's columns. Only some buttons use it.
        self.column_selector = QComboBox()
        self.column_selector.tool_tip = (
            'Column used by Fill Median and Fill Mode.'
        )

        # Add more buttons for the data cleaning functions.
        self.count_na_button = QPushButton('Count Missing')
        self.count_na_button.tool_tip = 'Count the total missing values in the dataset.'
        self.count_na_button.clicked.connect(self.countMissingValues)

        self.fill_median_button = QPushButton('Fill Median')
        self.fill_median_button.tool_tip = (
            'Fill missing values in the selected numeric column with its median.'
        )
        self.fill_median_button.clicked.connect(self.fillMissingMedian)

        self.fill_mode_button = QPushButton('Fill Mode')
        self.fill_mode_button.tool_tip = (
            'Fill missing values in the selected column with its most common value.'
        )
        self.fill_mode_button.clicked.connect(self.fillMissingMode)

        self.drop_na_button = QPushButton('Drop Excess NA')
        self.drop_na_button.tool_tip = 'Drop columns that are more than 50% missing.'
        self.drop_na_button.clicked.connect(self.dropExcessiveNAColumns)

        self.remove_duplicates_button = QPushButton('Remove Duplicates')
        self.remove_duplicates_button.tool_tip = 'Remove duplicate rows.'
        self.remove_duplicates_button.clicked.connect(self.removeDuplicates)

        self.general_clean_button = QPushButton('Clean Data')
        self.general_clean_button.tool_tip = (
            'Remove duplicates, drop mostly-empty columns, and fill missing values.'
        )
        self.general_clean_button.clicked.connect(self.generalClean)

        # These controls only make sense once a dataset is loaded, so we keep
        # them in a list to enable/disable them all at once.
        self.data_buttons = [
            self.count_na_button,
            self.fill_median_button,
            self.fill_mode_button,
            self.drop_na_button,
            self.remove_duplicates_button,
            self.general_clean_button
        ]
        self.setDataControlsEnabled(False)

        # Actually add the created widgets to the row in the UI.
        processing_row = QHBoxLayout()
        processing_row.add_widget(QLabel('Column:'))
        processing_row.add_widget(self.column_selector)
        processing_row.add_widget(self.count_na_button)
        processing_row.add_widget(self.fill_median_button)
        processing_row.add_widget(self.fill_mode_button)
        processing_row.add_widget(self.drop_na_button)
        processing_row.add_widget(self.remove_duplicates_button)
        processing_row.add_widget(self.general_clean_button)

        # Table that shows the dataset. Cells are read-only and clicking a column "title cell" sorts the whole column.
        self.table = QTableWidget()
        self.table.edit_triggers = QAbstractItemView.EditTrigger.NoEditTriggers
        self.table.word_wrap = False

        ##Visualization display and variable selection...
        visualization_label = QLabel('Visualization:')

        # Chart type selection.
        self.chart_type = QComboBox()
        self.chart_type.add_items([
            'Histogram',
            'Line Graph',
            'Scatterplot',
            'Bar Chart',
            'Box Plot'
        ])

        # Variable selection.
        self.x_variable = QComboBox()
        self.y_variable = QComboBox()

        # Generate graph button.
        self.generate_button = QPushButton('Generate Graph')
        self.generate_button.clicked.connect(self.generateGraph)
        self.generate_button.enabled = False

        # Update variable selection when chart type changes.
        self.chart_type.currentTextChanged.connect(
            self.updateVariableSelection
        )

        # Theme selection.
        self.theme_selector = QComboBox()
        self.theme_selector.add_items(plot.THEMES.keys())

        # Visualization controls layout.
        controls_layout = QHBoxLayout()
        controls_layout.spacing = 8

        controls_layout.add_widget(QLabel('Chart Type:'))
        controls_layout.add_widget(self.chart_type)
        controls_layout.add_spacing(100)

        controls_layout.add_widget(QLabel('X Variable:'))
        controls_layout.add_widget(self.x_variable)
        controls_layout.add_spacing(100)

        controls_layout.add_widget(QLabel('Y Variable:'))
        controls_layout.add_widget(self.y_variable)
        controls_layout.add_spacing(100)

        controls_layout.add_stretch()

        controls_layout.add_widget(QLabel('Theme:'))
        controls_layout.add_widget(self.theme_selector)

        controls_layout.add_widget(self.generate_button)

        # Graph display.
        self.graph_display = QLabel('Generate a graph to display it here.')
        self.graph_display.alignment = Qt.AlignmentFlag.AlignCenter
        self.graph_display.set_minimum_height = 300
        self.graph_display.scaled_contents = True
        self.graph_display.set_style_sheet = (
            'background-color: white; color: black;'
        )

        # Separate layout for the graph.
        self.graph_layout = QVBoxLayout()
        self.graph_layout.add_widget(self.graph_display)

        # Visualization layout.
        self.visualization_layout = QVBoxLayout()
        self.visualization_layout.add_widget(visualization_label)
        self.visualization_layout.add_layout(controls_layout)
        self.visualization_layout.add_layout(self.graph_layout, 1)

        # Disable Y variable for the default histogram.
        self.updateVariableSelection()

        # Layout stuff.
        main_layout = QVBoxLayout()
        main_layout.add_layout(top_row)
        main_layout.add_layout(processing_row)
        main_layout.add_widget(self.table, 1)
        main_layout.add_layout(self.visualization_layout, 2)
        self.set_layout(main_layout)

        # Sets window size and shows the window
        self.resize(1200, 800)
        self.show()

    def selectDataset(self):
        file_name, _ = QFileDialog.get_open_file_name(
            self, 'Select a Dataset', 'datasets', 'CSV Files (*.csv)')

        # The dialog was closed before choosing a file.
        if file_name == '':
            return

        df = data.load_csv(file_name)
        if df is None:
            return

        self.dataset_box.text = os.path.basename(file_name)
        self.showTable(df)

        # Update visualization with the selected dataset.
        self.df = df
        self.setDataControlsEnabled(True)
        self.updateColumnSelection()
        self.updateVariableSelection()
        self.generate_button.enabled = not df.empty

    def setDataControlsEnabled(self, enabled):
        self.column_selector.enabled = enabled
        for button in self.data_buttons:
            button.enabled = enabled

    def updateColumnSelection(self):
        # Remember the choice so cleaning operations don't reset it.
        previous = self.column_selector.current_text
        self.column_selector.clear()

        if self.df is None:
            return

        columns = [str(column) for column in self.df.columns]
        self.column_selector.add_items(columns)

        # Keep the previous selection if that column still exists.
        if previous in columns:
            self.column_selector.current_text = previous

    # Returns the column chosen in the dropdown, or None.
    def selectedColumn(self):
        column = self.column_selector.current_text
        if not column:
            QMessageBox.warning(
                self,
                'Missing Column',
                'Please select a column.'
            )
            return None
        return column

    # Function to refres the data view.
    def refreshDataView(self):
        self.showTable(self.df)
        self.updateColumnSelection()
        self.updateVariableSelection()
        self.generate_button.enabled = self.df is not None and not self.df.empty
        self.resetGraph()

    # Put the graph area back to the placeholder text.
    def resetGraph(self):
        self.graph_display.clear()
        self.graph_display.text = 'Generate a graph to display it here.'

    # This applies a data function to the correct columns in the table.
    def applyDataFunction(self, function, *args):
        # Set to "None" when no dataset loaded.
        if self.df is None:
            return

        try:
            # Work on a copy so a failed operation leaves the table unchanged.
            result = function(self.df.copy(), *args)
        except Exception as error:
            # Show the error in a popup instead of crashing the app.
            QMessageBox.warning(
                self,
                'Data Processing Error',
                str(error)
            )
            return

        # The function produced no new dataframe, so leave everything as it is.
        if result is None:
            return

        self.df = result
        self.refreshDataView()

    def countMissingValues(self):
        if self.df is None:
            return

        total = data.count_total_na(self.df)
        QMessageBox.information(
            self,
            'Missing Values',
            f'Total missing values: {total}'
        )

    # Data may have na values, so this replaces the nav values
    # with the median of the dataset.
    def fillMissingMedian(self):
        column = self.selectedColumn()
        if column is None:
            return
        self.applyDataFunction(data.fill_na_median, column)

    # Data may have na values, so this replaces the nav values
    # with the mode of the dataset.
    def fillMissingMode(self):
        column = self.selectedColumn()
        if column is None:
            return
        self.applyDataFunction(data.fill_na_mode, column)

    def dropExcessiveNAColumns(self):
        self.applyDataFunction(data.drop_excessive_na_columns)

    def removeDuplicates(self):
        self.applyDataFunction(data.remove_duplicates)

    def generalClean(self):
        self.applyDataFunction(data.general_clean)

    # Fill the table widget with the contents of a dataframe.
    def showTable(self, df):
        # Temporarily disable sorting before filling in the table.
        self.table.sorting_enabled = False
        self.table.clear()

        # Remove "sort indicator" from previous datasets.
        self.table.horizontal_header().set_sort_indicator(-1, Qt.SortOrder.AscendingOrder)

        self.table.row_count = len(df)
        self.table.column_count = len(df.columns)
        self.table.set_horizontal_header_labels([str(col) for col in df.columns])
        # See https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.itertuples.html.
        for row, values in enumerate(df.itertuples(index=False, name=None)):
            for col, value in enumerate(values):
                if pd.isna(value):
                    text = 'N/A'
                else:
                    text = str(value)
                self.table.set_item(row, col, SortableItem(text))

        self.table.sorting_enabled = True

    def updateVariableSelection(self):
        chart = self.chart_type.current_text

        # Clear previous variable options.
        self.x_variable.clear()
        self.y_variable.clear()

        # Histogram and Box Plot only need one variable.
        single_variable = chart in ['Histogram', 'Box Plot']

        self.y_variable.enabled = not single_variable

        # Stop if no dataset has been selected.
        if self.df is None:
            return

        # Get all column names.
        columns = self.df.columns.tolist()

        # Get numerical column names.
        numeric_columns = self.df.select_dtypes(
            include='number'
        ).columns.tolist()

        # Set available variables based on chart type.
        if chart in ['Histogram', 'Box Plot']:
            self.x_variable.add_items(numeric_columns)

        elif chart == 'Scatterplot':
            self.x_variable.add_items(numeric_columns)
            self.y_variable.add_items(numeric_columns)

        elif chart == 'Line Graph':
            self.x_variable.add_items(columns)
            self.y_variable.add_items(numeric_columns)

        elif chart == 'Bar Chart':
            self.x_variable.add_items(columns)
            self.y_variable.add_items(numeric_columns)

    def generateGraph(self):
        print("Generate Graph button clicked")

        # Make sure a dataset is selected.
        if self.df is None:
            return

        # Get the selected chart, theme, and variables.
        chart = self.chart_type.current_text
        x_column = self.x_variable.current_text
        y_column = self.y_variable.current_text

        theme = self.theme_selector.current_text
        plot.set_theme(theme)

        print("Chart:", chart)
        print("X Variable:", x_column)
        print("Y Variable:", y_column)

        # Make sure an X variable is selected.
        if not x_column:
            QMessageBox.warning(
                self,
                'Missing Variable',
                'Please select an X variable.'
            )
            return

        function_names = {
            'Histogram': 'histogram',
            'Line Graph': 'line_graph',
            'Scatterplot': 'scatterplot',
            'Bar Chart': 'bar_chart',
            'Box Plot': 'box_plot'
        }

        if not hasattr(plot, function_names[chart]):
            QMessageBox.information(
                self,
                'Coming Soon',
                f'{chart} has not been implemented yet.'
            )
            return

        if chart in ['Line Graph', 'Scatterplot', 'Bar Chart']:
            if not y_column:
                QMessageBox.warning(
                    self,
                    'Missing Variable',
                    'Please select a Y variable.'
                )
                return
        try:
            # Generate the selected graph.
            if chart == 'Histogram':
                print("Generating histogram...")
                fig = plot.histogram(self.df, x_column)
                print("Histogram generated successfully.")

            elif chart == 'Line Graph':
                fig = plot.line_graph(
                    self.df, x_column, y_column
                )

            elif chart == 'Scatterplot':
                fig = plot.scatterplot(
                    self.df, x_column, y_column
                )

            elif chart == 'Bar Chart':
                fig = plot.bar_chart(
                    self.df, x_column, y_column
                )

            elif chart == 'Box Plot':
                fig = plot.box_plot(self.df, x_column)

            # Display the generated figure.
            self.displayGraph(fig)

        except Exception as error:
            QMessageBox.warning(
                self,
                'Visualization Error',
                str(error)
            )

    def displayGraph(self, fig):
        # Adjust the figure to match the display area.
        width = self.graph_display.width
        height = self.graph_display.height

        fig.set_size_inches(width / 100, height / 100)
        fig.tight_layout()

        # Create an in-memory image buffer.
        buffer = BytesIO()

        # Save the generated figure as a PNG image.
        fig.savefig(
            buffer,
            format='png',
            dpi=100,
            facecolor=fig.get_facecolor()
        )

        # Move to the beginning of the buffer.
        buffer.seek(0)

        # Convert the image into a QPixmap.
        pixmap = QPixmap()

        if not pixmap.load_from_data(buffer.read()):
            buffer.close()
            raise ValueError('Unable to load graph image.')

        # Display the graph.
        self.graph_display.pixmap = pixmap

        buffer.close()

        print('Graph image displayed successfully.')

# create a MyWindow object
my_win = MyWindow()

# Handle Ctrl+C so it works as expected.
signal.signal(signal.SIGINT, lambda *_: my_app.quit())
signal_timer = QTimer()
signal_timer.timeout.connect(lambda: None)
signal_timer.start(200)

# enter the Qt main loop and start to execute the Qt code
sys.exit(my_app.exec())
