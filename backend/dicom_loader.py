# import os
# import pydicom
# import numpy as np

# class UnoptimizedLoader:
#     def __init__(self, folder):
#         self.folder = folder
#         self.images = []

#     def load_all(self):
#         self.images.clear()
#         for f in os.listdir(self.folder):
#             if f.endswith(".dcm"):
#                 ds = pydicom.dcmread(os.path.join(self.folder, f))
#                 self.images.append(ds.pixel_array.astype(np.float32))
#         return self.images


# class OptimizedLoader:
#     def __init__(self, folder):
#         self.files = sorted([
#             os.path.join(folder, f)
#             for f in os.listdir(folder) if f.endswith(".dcm")
#         ])

#     def load_slice(self, index):
#         ds = pydicom.dcmread(self.files[index])
#         return ds.pixel_array.astype(np.float32)





























import os
import pydicom
import numpy as np

class UnoptimizedLoader:
    def __init__(self, folder):
        self.folder = folder
        self.images = []
        self.files = []

    def load_all(self):
        self.images.clear()
        self.files.clear()

        for f in os.listdir(self.folder):
            if f.endswith(".dcm"):
                path = os.path.join(self.folder, f)
                self.files.append(path)

                ds = pydicom.dcmread(path)
                img = ds.pixel_array.astype(np.float32)

                # INTENTIONALLY HEAVY COMPUTATION
                for _ in range(5):
                    img *= 1.01

                self.images.append(img)

    def get_slice(self, index):
        return self.images[index]



class OptimizedLoader:
    def __init__(self, folder):
        self.files = sorted([
            os.path.join(folder, f)
            for f in os.listdir(folder) if f.endswith(".dcm")
        ])

    def get_slice(self, index):
        ds = pydicom.dcmread(self.files[index])
        return ds.pixel_array.astype(np.float32)
