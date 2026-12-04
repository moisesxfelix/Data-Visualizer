import os
import sys
import pandas as pd
from PySide6.QtWidgets import (QApplication, QLineEdit, QComboBox,
                               QPushButton, QVBoxLayout, QHBoxLayout,
                               QLabel, QWidget,
                               QTableWidget, QTableWidgetItem,
                               QFileDialog, QAbstractItemView)
from PySide6.QtGui import (QPixmap)
from PySide6.QtCore import Slot
from PySide6.QtCore import Qt
from __feature__ import snake_case, true_property

import helperfunctions.plot as plot
import helperfunctions.data as data

my_app = QApplication([])

# Sort numbers (not text). See https://stackoverflow.com/questions/48496311/how-to-customize-sorting-behaviour-in-qtablewidget.
class SortableItem(QTableWidgetItem):
    def __lt__(self, other):
        try:
            return float(self.text()) < float(other.text())
        except ValueError:
            return self.text() < other.text()


class MyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Title stuff.
        self.window_title = 'Data Visualizer'

        # Currently loaded dataframe.
        self.df = None

        # Select dataset.
        self.dataset_box = QLineEdit()
        self.dataset_box.text = 'Select A Dataset...'
        self.dataset_box.read_only = True
        select_button = QPushButton('Select')
        select_button.clicked.connect(self.selectDataset)
        top_row = QHBoxLayout()
        top_row.add_widget(self.dataset_box, 1)
        top_row.add_widget(select_button)

        # Table.
        self.table = QTableWidget()
        self.table.edit_triggers = QAbstractItemView.EditTrigger.NoEditTriggers
        self.table.word_wrap = False

        # Left sidebar.
        self.print_button = QPushButton('Print to console')
        self.print_button.clicked.connect(self.printDf)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.add_widget(self.print_button)
        sidebar = QWidget()
        sidebar.set_layout(sidebar_layout)
        sidebar.set_fixed_width(150)

        # TODO (Lucy): Add Visualization display and variable selection GUI

        # Layout stuff.
        content_row = QHBoxLayout()
        content_row.add_widget(sidebar)
        content_row.add_widget(self.table, 1)
        main_layout = QVBoxLayout()
        main_layout.add_layout(top_row)
        main_layout.add_layout(content_row, 1)
        self.set_layout(main_layout)

        # Sets window size and shows the window
        self.resize(800, 600)
        self.show()

    def selectDataset(self):
        file_name, _ = QFileDialog.get_open_file_name(
            self, 'Select a Dataset', 'datasets', 'CSV Files (*.csv)')

        if file_name == '':
            return

        df = data.load_csv(file_name)
        if df is None:
            return

        self.df = df
        self.dataset_box.text = os.path.basename(file_name)
        self.showTable(self.df)

    def printDf(self):
        print(self.df)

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


# create a MyWindow object
my_win = MyWindow()

# enter the Qt main loop and start to execute the Qt code
sys.exit(my_app.exec())
