import sys
from PySide6.QtWidgets import (QApplication, QLineEdit, QComboBox, 
                               QPushButton, QVBoxLayout, QHBoxLayout,
                               QLabel, QWidget)
from PySide6.QtGui import (QPixmap)
from PySide6.QtCore import Slot
from __feature__ import snake_case, true_property

import helperfunctions.plot as plot
import helperfunctions.data as data

my_app = QApplication([])
class MyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Temporary code to get display on window
        label1 = QLabel('Hello World!')
        vbox = QVBoxLayout()
        vbox.add_widget(label1)

        # TODO (Edwin): Add Dataset selection and Table Display GUI
        
        


        # TODO (Lucy): Add Visualization display and variable selection GUI




        #Sets layout and window size
        self.set_layout(vbox)
        self.resize(800,600)
        self.show()

# create a MyWindow object
my_win = MyWindow()

# enter the Qt main loop and start to execute the Qt code
sys.exit(my_app.exec())