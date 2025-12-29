import time
import psutil
from backend.dicom_loader import UnoptimizedLoader, OptimizedLoader
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QPushButton, QFileDialog,
    QVBoxLayout, QHBoxLayout, QSlider, QLabel
)
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QTimer

from backend.dicom_loader import OptimizedLoader
from backend.image_processor import window_level, zoom_image
from backend.measurement import measure_distance
from frontend.image_viewer import ImageViewer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Medical Image Viewer")
        self.resize(900, 1000)
        self.folder = None
        self.loader = None
        self.mode_label = QLabel("Mode: Unoptimized")

        self.unopt_btn = QPushButton("Unoptimized Mode")
        self.unopt_btn.clicked.connect(self.use_unoptimized)

        self.opt_btn = QPushButton("Optimized Mode")
        self.opt_btn.clicked.connect(self.use_optimized)


        # Viewer
        self.viewer = ImageViewer()
        self.viewer.points_selected.connect(self.calculate_measurement)

        # Sliders
        self.slice_slider = QSlider(Qt.Horizontal)
        self.slice_slider.valueChanged.connect(self.update_image)

        self.zoom_slider = QSlider(Qt.Horizontal)
        self.zoom_slider.setMinimum(50)
        self.zoom_slider.setMaximum(300)
        self.zoom_slider.setValue(100)
        self.zoom_slider.valueChanged.connect(self.update_image)

        self.window_slider = QSlider(Qt.Horizontal)
        self.window_slider.setMinimum(50)
        self.window_slider.setMaximum(2000)
        self.window_slider.setValue(400)
        self.window_slider.valueChanged.connect(self.update_image)

        self.level_slider = QSlider(Qt.Horizontal)
        self.level_slider.setMinimum(-1000)
        self.level_slider.setMaximum(1000)
        self.level_slider.setValue(40)
        self.level_slider.valueChanged.connect(self.update_image)

        self.zoom_slider.setMinimum(50)
        self.zoom_slider.setMaximum(200)
        self.zoom_slider.setValue(100)

        self.zoom_slider.valueChanged.connect(self.viewer.set_zoom)

        # Buttons
        self.load_btn = QPushButton("Load DICOM Folder")
        self.load_btn.clicked.connect(self.load_folder)

        self.lung_btn = QPushButton("Lung")
        self.lung_btn.clicked.connect(lambda: self.set_preset(1500, -600))

        self.brain_btn = QPushButton("Brain")
        self.brain_btn.clicked.connect(lambda: self.set_preset(600, 2000))

        self.chest_btn = QPushButton("Chest")
        self.chest_btn.clicked.connect(lambda: self.set_preset(400, 40))

        self.info = QLabel("Load DICOM Folder")

        # Layouts
        controls = QHBoxLayout()
        controls.addWidget(self.unopt_btn)
        controls.addWidget(self.opt_btn)
        controls.addWidget(self.mode_label)

        controls.addWidget(self.load_btn)
        controls.addWidget(self.lung_btn)
        controls.addWidget(self.brain_btn)
        controls.addWidget(self.chest_btn)

        sliders = QVBoxLayout()
        sliders.addWidget(QLabel("Slice"))
        sliders.addWidget(self.slice_slider)
        sliders.addWidget(QLabel("Zoom"))
        sliders.addWidget(self.zoom_slider)
        sliders.addWidget(QLabel("Window"))
        sliders.addWidget(self.window_slider)
        sliders.addWidget(QLabel("Level"))
        sliders.addWidget(self.level_slider)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.viewer)
        main_layout.addLayout(controls)
        main_layout.addLayout(sliders)
        main_layout.addWidget(self.info)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Data
        self.loader = None
        self.current_image = None

        self.cpu_label = QLabel("CPU: 0% | RAM: 0%")
        self.cpu_label.setAlignment(Qt.AlignCenter)

        # Add to main layout, bottom
        main_layout.addWidget(self.cpu_label)

        # Timer for updating
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_system_usage)
        self.timer.start(1000)  # update every 1 second

    # ---------- LOGIC ----------

    def load_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select DICOM Folder")
        if not folder:
            return

        self.folder = folder

        # Default optimized mode
        # Default UNOPTIMIZED mode
        self.loader = UnoptimizedLoader(self.folder)
        self.loader.load_all()   # HEAVY CPU LOAD

        self.slice_slider.setMinimum(0)
        self.slice_slider.setMaximum(len(self.loader.images) - 1)
        self.slice_slider.setValue(0)

        self.mode_label.setText("Mode: Unoptimized")
        self.update_image()

        print("Loaded folder:", self.folder)
        print("Total images:", len(self.loader.images))



    def update_image(self):
        if not self.loader:
            return

        index = self.slice_slider.value()

        image = self.loader.get_slice(index)

        window = self.window_slider.value()
        level = self.level_slider.value()
        image = window_level(image, window, level)

        # zoom_factor = self.zoom_slider.value() / 10.0
        # image = zoom_image(image, zoom_factor)

        self.viewer.set_image(image)
        start = time.time()
        image = self.loader.get_slice(index)
        end = time.time()

        load_time = (end - start) * 1000
        self.info.setText(f"Load Time: {load_time:.2f} ms")



    def calculate_measurement(self, p1, p2):
        # QPoint → pixel coordinates
        p1 = (p1.x(), p1.y())
        p2 = (p2.x(), p2.y())

        # pixel spacing (temporary default)
        pixel_spacing = (1.0, 1.0)

        dist = measure_distance(p1, p2, pixel_spacing)
        self.info.setText(f"Measured Distance: {dist:.2f} mm")



    def use_unoptimized(self):
        if not self.folder:
            return

        self.loader = UnoptimizedLoader(self.folder)
        self.loader.load_all()  # HEAVY CPU LOAD

        self.slice_slider.setMaximum(len(self.loader.images) - 1)
        self.mode_label.setText("Mode: Unoptimized")
        self.update_image()



    def use_optimized(self):
        if not self.folder:
            return

        self.loader = OptimizedLoader(self.folder)
        self.slice_slider.setMaximum(len(self.loader.files) - 1)
        self.mode_label.setText("Mode: Optimized")
        self.update_image()


    def set_preset(self, window, level):
        self.window_slider.setValue(window)
        self.level_slider.setValue(level)

    def update_system_usage(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        self.cpu_label.setText(f"CPU: {cpu}% | RAM: {ram}%")
