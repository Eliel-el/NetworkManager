import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QMainWindow

class MyWindow(QMainWindow):
    def __int__(self, win):
        super().__init__()
        self.win = win
        self.win.setWindowTitle("My APP")
        self.win.setGeometry(100,100,450,450)
        
if __name__ == '__main__':
    app = QApplication(sys.argv)
    root = QMainWindow()
    myapp = MyWindow(root)
    
    myapp.show()
    sys.exit(app.exec_())
    