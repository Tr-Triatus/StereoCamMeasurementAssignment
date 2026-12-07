# Pengukuran Subjek dan Objek Menggunakan Stereo Camera
**Mata Kuliah: Pengolahan Citra dan Video (PCV)**
**Nama/NRP: Duta Ksatria Iswanto/5024241042**

## 1. Deskripsi Proyek
Proyek ini bertujuan untuk mengukur tinggi orang (subjek) dan dimensi benda yang dipegang (objek) dengan stereo camera. Pengukuran dilakukan dengan memanfaatkan teknik stereo vision menggunakan dua kamera, yaitu kamera kiri dan kanan. Video yang diambil menggunakan stereo camera diproses untuk mendapat informasi disparity yang kemudian dipakai untuk memperkirakan jarak serta ukuran nyata dari subjek dan objek dalam satuan sentimeter (cm). Program ini dibuat menggunakan Python dengan library OpenCV dan NumPy.

## 2. Isi Direktori
Berikut adalah struktur file dalam repository:

| File / Folder | Keterangan |
|---|---|
| `calibration_images/` | Kumpulan gambar yang diambil dengan stereo camera dan dipakai untuk kalibrasi |
| `calibration_images_OLD` | Kumpulan gambar kalibrasi yang tidak dipakai lagi karena alasan tertentu |
| `calibrate.py` | Program untuk kalibrasi kamera individual dan stereo menggunakan gambar-gambar dari `calibration_images/` |
| `capture.py` | Program untuk mengambil gambar checkerboard menggunakan stereo camera yang akan digunakan untuk kalibrasi |
| `record.py` | Program untuk merekam video dari stereo camera |
| `rectify.py` | Program utama untuk rectification, disparity check, estimasi jarak, dan pengukuran dimensi |
| `stereo_calibration.npz` | File yang menyimpan parameter hasil kalibrasi |
| `testcam.py` | Program yang digunakan untuk menguji kamera stereo |
| `left.mp4` | Video hasil rekaman yang didapat dari kamera kiri stereo camera |
| `right.mp4` | Video hasil rekaman yang didapat dari kamera kanan stereo camera |

## 3. Ringkasan Metode
Secara garis besar, proses pengukuran dilakukan dalam urutan berikut:

### 3-1. Kalibrasi Stereo Camera
Kalibrasi stereo camera dilakukan dengan menangkap beberapa gambar checkerboard pattern dengan ukuran 9 * 6 inner corners dan panjang sisi 25mm dan memproses hasil tangkapan. Proses kalibrasi akan menghasilkan parameter intrinsik masing-masing kamera pada stereo camera dan hubungan posisi antara kedua kamera.

### 3-2. Stereo Rectification
Proses stereo rectification merupakan proses penyelarasan citra kiri dan kanan berdasarkan parameter hasil kalibrasi. Proses ini dilakukan menggunakan fungsi OpenCV:
- `cv2.stereoRectify()`
- `cv2.initUndistortRectifyMap()`
- `cv2.remap()`
tujuannya adalah agar titik yang sama pada kedua citra berada pada baris horizontal yang sama. Pengecekan hasil rectification dilakukan dengan cara menampilkan garis panduan pada kedua citra. Jika rectification berhasil, titik yang bersesuaian akan berada di baris yang sama.

### 3-3. Perhitungan Disparity dan Jarak
Disparity sendiri adalah perbedaan posisi horizontal antara titik yang bersesuaian pada citra kiri dan kanan. Perhitungan disparity dilakukan menggunakan algoritma Stereo Block Matching (StereoBM) dari OpenCV. Estimasi jarak subjek dan objek dari kamera dapat dirumuskan dengan:
$$
Z = \frac{f \times B}{d}
$$
dengan :
- `Z` adalah jarak subjek/objek dari kamera (mm)
- `f` adalah focal length kamera dalam (px)
- `B` adalah baseline stereo camera (mm)
- `d` adalah disparity stereo camera (px)

Nilai disparity yang dipakai dalam pengukuran didapatkan dari median nilai disparity positif di dalam area yang dipilih.

### 3-4. Pengukuran Dimensi
Pengukuran dilakukan dengan memilih Region of Interest (ROI) secara manual pada citra kiri yang telah melalui proses rectification. ROI ini akan digunakan untuk menentukan area subjek atau objek yang akan diukur. Ukuran piksel pada ROI kemudian dikonversi menjadi ukuran sebenarnya menggunakan estimasi jarak dan focal length:
$$
\text{Dimensi (mm)} =
\frac{\text{Dimensi (piksel)} \times Z}{f}
$$
Hasil kemudian dikonversi ke sentimeter dengan membaginya dengan 10. Program menghasilkan estimasi lebar dan tinggi ROI. Interpretasi dimensi objek bergantung pada orientasi objek saat direkam dan area yang dipilih.

## 4. Proses dan Hasil

### 4-1. Kalibrasi Stereo
Kalibrasi dilakukan menggunakan checkerboard pattern dengan spesifikasi:
| Parameter | Nilai |
|---|---|
| Jumlah inner corners | 9 * 6 |
| Panjang sisi kotak | 25 mm |
| Resolusi kamera | 640 × 480 piksel |
| Baseline hasil kalibrasi | ±106,97 mm |
Hasil kalibrasi disimpan dalam file `stereo_calibration.npz` yang berisi parameter intrinsik, distorsi, rotasi, dan translasi kedua kamera.

![Hasil kalibrasi](Documentation/Documentation-calibrate.png)

### 4-2. Hasil Stereo Rectification
Setelah parameter kalibrasi didapatkan, kedua video diproses menggunakan stereo rectification. Garis horizontal berwarna hijau ditampilkan pada citra kiri dan kanan dengan interval 40 piksel untuk membantu menunjukkan keselarasan baris setelah rectification.

![Tampilan kedua kamera setelah rectification](Documentation/Documentation-rectify.png)

### 4-3. Hasil Disparity
Perhitungan disparity dilakukan menggunakan `cv2.StereoBM_create()` dengan konfigurasi:
| Parameter | Nilai |
|---|---:|
| `numDisparities` | 192 |
| `blockSize` | 15 |
| `uniquenessRatio` | 10 |
Hasil perhitungan ditampilkan dalam bentuk disparity. Area dengan nilai disparity positif digunakan sebagai informasi untuk memperkirakan kedalaman.

![Tampilan disparity yang didapat dari kedua kamera](Documentation/Documentation-disparity.png)

### 4-4. Hasil Pengukuran
Pengukuran dilakukan terhadap subjek dan objek. Pemilihan ROI dilakukan secara manual melalui jendela citra rectified. Program kemudian menghitung median disparity di dalam ROI untuk memperkirakan jarak dan dimensi sebenarnya.

Hasil pengukuran yang didapat adalah sebagai berikut:
| Subjek / Objek | Dimensi | Hasil Program |
|---|---|---:|
| Orang | Tinggi | 174.96cm |
| Payung | Panjang | 81.37cm |
| Payung | Ketebalan | 6.08cm |

![Keluaran program berupa hasil pengukuran](Documentation/Documentation-result.png)

## 5. Evaluasi Pengukuran
Evaluasi dilakukan dengan membandingkan hasil pengukuran program dengan ukuran sebenarnya yang didapat secara manual. Persentase error dapat dihitung dengan rumus:

$$
\text{Error (\%)} =
\frac{|\text{Hasil Program} - \text{Ukuran Asli}|}
{\text{Ukuran Asli}} \times 100\%
$$

Berikut adalah hasil perbandingan yang didapat:
| Subjek / Objek | Dimensi | Ukuran Asli | Hasil Program | Error |
|---|---|---:|---:|---:|
| Orang | Tinggi | 165cm | 174.96cm | 6.04% |
| Payung | Panjang | 67cm | 81.37cm | 21.45% |
| Payung | Tebal | 5cm | 6.08cm | 21.6% |

### Catatan dan Pembahasan
Dari hasil pengujian, pengukuran tinggi subjek menghasilkan error sebesar 6.04%, yang berarti estimasi tinggi subjek cukup mendekati ukuran sebenarnya. Sementara itu, pengukuran panjang dan ketebalan objek menghasilkan error sebesar 21.45% dan 21.6% secara berurutan, di mana hal ini dapat disebabkan oleh beberapa faktor:
- Hasil kalibrasi dan rectification stereo camera yang kurang tepat
- Kurangnya kualitas nilai disparity yang diperoleh
- Kurang presisinya pemilihan manual area ROI

## 6. Cara Menjalankan Program

### 6-1. Persyaratan
Program ini membutuhkan Python 3 serta library OpenCV dan NumPy.

Install library dengan perintah:
```bash
pip install opencv-python numpy
```

### 6-2. File yang Dibutuhkan
Pastikan file berikut berada dalam satu direktori:
- `rectify.py`
- `stereo_calibration.npz`
- `left.mp4`
- `right.mp4`

### 6-3. Menjalankan Program
Jalankan program dengan perintah:
```bash
python rectify.py
```
Program akan membaca video dari kamera kiri dan kanan, lalu akan melakukan proses rectification dan perhitungan disparity.

### 6-4. Pengukuran
1. Tekan tombol `S` untuk memulai proses pengukuran.
2. Pilih jenis pengukuran melalui terminal:
   - `1` untuk mengukur subjek.
   - `2` untuk mengukur objek.
3. Pilih area yang ingin diukur menggunakan mouse pada tampilan gambar.
4. Tekan `ENTER` atau `SPACE` untuk mengonfirmasi area.
5. Program akan menampilkan estimasi jarak dan dimensi area yang dipilih.
6. Tekan `Q` untuk keluar dari program.

---

## 7. Teknologi yang Digunakan
- **Python** — Bahasa pemrograman utama.
- **OpenCV** — Pengolahan citra, kalibrasi kamera, rectification, disparity, dan pengukuran.
- **NumPy** — Operasi matriks dan perhitungan numerik.

---

## Video Demonstrasi
Video demonstrasi program dapat dilihat melalui tautan berikut:
[Link video demonstrasi](https://youtu.be/B-_he-6-Pxg)