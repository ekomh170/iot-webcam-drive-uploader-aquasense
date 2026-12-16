# IoT Webcam Drive Uploader

Program Python yang mengambil gambar dari webcam setiap 5 menit dan mengunggahnya otomatis ke Google Drive. Tugas 14 mata kuliah IoT.

Gambar yang gagal diunggah tidak hilang. Gambar disimpan dulu di `captures/pending/` dan dikirim ulang di siklus berikutnya.

## Identitas

| Data        | Isi                              |
| ----------- | -------------------------------- |
| Nama        | Eko Muchamad Haryono             |
| NIM         | 0110223079                       |
| Kelompok    | AquaSense - Automatic Rain Gauge |
| Mata kuliah | IoT, Kelas Senin                 |

## Kebutuhan

- Python 3.10 atau lebih baru
- Webcam (bawaan laptop atau USB)
- Akun Google

## Pengaturan Google Drive API

1. Buat project baru di [Google Cloud Console](https://console.cloud.google.com/), lalu aktifkan **Google Drive API**.
2. Isi data aplikasi di **Google Auth Platform** dengan tipe pengguna **External**.
3. Tambahkan Gmail yang dipakai sebagai **Test user**.
4. Buat OAuth client dengan tipe **Desktop app**, lalu simpan file JSON-nya sebagai `credentials/credentials.json`.

Program memakai scope `drive.file`, jadi aksesnya terbatas pada file dan folder yang dibuat oleh program ini.

## Cara menjalankan

Pasang library:

```
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`. Nilai bawaannya sudah bisa dipakai.

| Variabel            | Bawaan                | Arti                              |
| ------------------- | --------------------- | --------------------------------- |
| `CAMERA_INDEX`      | `0`                   | Nomor webcam, 0 = webcam bawaan   |
| `INTERVAL_SECONDS`  | `300`                 | Jarak antargambar dalam detik     |
| `DRIVE_FOLDER_NAME` | `IoT-Webcam-Captures` | Nama folder utama di Google Drive |
| `JPEG_QUALITY`      | `90`                  | Kualitas JPG, 1 sampai 100        |

Uji satu gambar:

```
python main.py --once
```

Saat pertama dijalankan, browser terbuka untuk login Google. Token disimpan di `credentials/token.json`, jadi login berikutnya tidak perlu browser.

Jalankan setiap 5 menit (Ctrl+C untuk berhenti):

```
python main.py
```

## Hasil

Program diuji pada 15 Desember 2026 di Windows 10 dengan Python 3.10. Kelima gambar terunggah tanpa ada yang gagal.

Folder hasil di Google Drive: [IoT-Webcam-Captures](https://drive.google.com/drive/folders/10eO2UjAeMUDQay3CEvRDk7mGRKs_QSTF?usp=sharing)

```
IoT-Webcam-Captures/
└── 2026-12-15/
    ├── webcam_2026-12-15_21-37-40.jpg   uji python main.py --once
    ├── webcam_2026-12-15_21-38-58.jpg   putaran 5 menit ke-1
    ├── webcam_2026-12-15_21-43-50.jpg   putaran ke-2
    ├── webcam_2026-12-15_21-48-51.jpg   putaran ke-3
    └── webcam_2026-12-15_21-53-51.jpg   putaran ke-4
```

Jarak antargambar dalam putaran 5 menit adalah 4 menit 52 detik, 5 menit 1 detik, dan 5 menit pas. Jadwalnya tetap di detik ke-48 karena dihitung dari waktu mulai (21:38:48). Gambar pertama terlambat 10 detik karena webcam lebih lama terbuka di percobaan pertama.

Setiap gambar diberi timestamp di kiri bawah. Catatan program tampil di terminal dan tersimpan di `logs/app.log`. Berikut potongan log dari uji tersebut, dengan link file dipersingkat:

```
2026-12-15 21:38:48 | INFO    | Program dimulai, interval 300 detik. Tekan Ctrl+C untuk berhenti.
2026-12-15 21:38:58 | INFO    | Gambar diambil: webcam_2026-12-15_21-38-58.jpg (41 KB)
2026-12-15 21:39:02 | INFO    | Terunggah ke Google Drive: webcam_2026-12-15_21-38-58.jpg (https://drive.google.com/file/d/…/view?usp=drivesdk)
2026-12-15 21:39:02 | INFO    | Pengambilan berikutnya: 21:43:48
2026-12-15 21:43:50 | INFO    | Gambar diambil: webcam_2026-12-15_21-43-50.jpg (46 KB)
2026-12-15 21:43:53 | INFO    | Terunggah ke Google Drive: webcam_2026-12-15_21-43-50.jpg (https://drive.google.com/file/d/…/view?usp=drivesdk)
2026-12-15 21:43:53 | INFO    | Pengambilan berikutnya: 21:48:48
2026-12-15 21:48:51 | INFO    | Gambar diambil: webcam_2026-12-15_21-48-51.jpg (43 KB)
2026-12-15 21:48:55 | INFO    | Terunggah ke Google Drive: webcam_2026-12-15_21-48-51.jpg (https://drive.google.com/file/d/…/view?usp=drivesdk)
2026-12-15 21:48:55 | INFO    | Pengambilan berikutnya: 21:53:48
2026-12-15 21:53:51 | INFO    | Gambar diambil: webcam_2026-12-15_21-53-51.jpg (43 KB)
2026-12-15 21:53:55 | INFO    | Terunggah ke Google Drive: webcam_2026-12-15_21-53-51.jpg (https://drive.google.com/file/d/…/view?usp=drivesdk)
```

## Struktur folder

```
iot-webcam-drive-uploader-aquasense/
├── main.py                  Loop utama dan jadwal 5 menit
├── webcam_uploader/
│   ├── __init__.py
│   ├── config.py            Membaca dan memeriksa konfigurasi
│   ├── camera.py            Mengambil gambar dan menulis timestamp
│   ├── drive_client.py      Login, membuat folder, mengunggah gambar
│   └── logger.py            Mencatat log ke terminal dan file
├── credentials/             credentials.json, token.json (tidak ikut ke GitHub)
├── captures/                pending/ dan uploaded/, dibuat otomatis (tidak ikut ke GitHub)
├── logs/                    app.log, dibuat otomatis (tidak ikut ke GitHub)
├── docs/screenshots/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```
