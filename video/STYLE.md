# Panduan gaya video animasi penjelasan

Panduan ini adalah gaya bawaan skill. Ikuti apa adanya supaya hasilnya sama persis dengan video yang sudah ada. Kalau pemilik proyek meminta lain, catat permintaannya di berkas gaya proyek itu sendiri, lalu ikuti permintaan tersebut.

## 1. Aturan dasar

| Aturan | Artinya |
|---|---|
| Bukan slide | Tiap adegan adalah tempat dengan orang yang sedang melakukan sesuatu. Tidak ada kartu berisi teks dan butir. |
| Narator ditambah dialog pendek | Narator di luar layar menjelaskan; tokoh bicara singkat lewat balon. |
| Kartun datar | Bentuk sederhana, warna rata, tanpa gradasi dan bayangan rumit. |
| Tanpa wajah, kepala melayang | Kepala bulat tanpa mata atau mulut, terpisah sedikit dari badan, dan bergerak naik-turun pelan. |
| Semua perempuan berhijab | Berlaku untuk setiap tokoh perempuan, besar maupun kecil. |
| Sedikit teks | Ikon dan gambar menggantikan kata. |
| Bahasa narasi | Bawaan: bahasa Inggris. Suara Kokoro yang dipakai di sini hanya bahasa Inggris. |

Semua tokoh digambar sendiri sebagai SVG. Tidak menyalin karakter pihak lain dan tidak ada logo merek.

## 2. Tiga tampilan kamera

Pakai bergantian. Jangan memakai tampilan yang sama di dua adegan berturut-turut.

| Tampilan | Bentuk | Dipakai untuk |
|---|---|---|
| A. Pemandangan lebar | `village()` di `kit.py`: bukit, rumah, pohon, jalan, pompa angguk, awan | Membuka dan menutup cerita |
| B. Karakter besar dari dekat | Tokoh skala sekitar 2,4, latar dua warna miring dengan lingkaran pucat | Dialog, dan saat satu orang mengerjakan sesuatu |
| C. Dunia mini di atas pulau | `island()`, tokoh mini, bendera nama tempat | Hubungan antarpihak dan data yang berpindah tempat |

Di setiap adegan selalu ada yang bergerak: kepala mengambang, kepala mengangguk saat bicara, pompa angguk, awan, pulau naik-turun, kamera mendekat pelan.

## 3. Pemeran bawaan

Bentuk tubuh semua pemeran sama: kepala bulat tanpa wajah yang melayang di atas badan, badan kotak membulat, tangan dan kaki sederhana. Yang membedakan adalah warna, penutup kepala, dan benda yang dipegang. Tabel `CAST` di `kit.py` menyimpan nama, suara, volume, dan fungsi gambarnya.

| Fungsi (besar / mini) | Peran | Ciri | Suara Kokoro (volume) |
|---|---|---|---|
| `officer` / `mini_officer` | Petugas lapangan | Helm putih, hijab biru tua `#1D4E89`, rompi oranye `#F97316`, baju biru `#3B82C4`, tablet | `af_heart` (0,85–0,9) |
| `villager` / `mini_villager` | Warga | Caping `#E7C56B`, baju merah bata `#B5533C` | `bm_george` (0,75) |
| `admin` / `mini_admin` | Admin | Peci hitam, kaus ungu `#5B4BB7`, tali dan kartu ID, cap atau kunci pas | `am_adam` (0,55) |
| `verifier` / `mini_verifier` | Pemeriksa | Hijab merah marun `#9D2B4A`, blazer hijau toska `#0F8A78`, kaca pembesar | `bf_emma` (0,6–0,65) |
| `manager` / `mini_manager` | Manajer | Jas gelap `#3F4C63`, dasi merah | `am_adam` (0,5); usulan `am_fenrir` |
| `top_management` / `mini_top` | Pimpinan | Perempuan, hijab merah muda, blazer ungu gelap | belum dipakai |
| `mini_officer2` | Petugas kedua | Rompi hijau | belum dipakai |
| narator | Di luar layar | | `am_michael` (1,0) |

Nama tokoh (misalnya "Sari") boleh ditulis di label dan narasi sesuai cerita; gambarnya tetap dari fungsi di atas.

## 4. Benda dan dunia

| Benda | Fungsi di `kit.py` |
|---|---|
| Desa lebar, rumah, pohon, palem, awan, pompa angguk, truk | `village()`, `house()`, `tree()`, `palm()`, `cloud()`, `pumpjack()`, `truck()` |
| Pulau melayang, dataran tebal | `island()`, `plateau()`, `hood()` |
| Kartu rekaman dengan status | `rec_card()`, `chip()` (Draft abu `#E2E8F0`, Waiting for verification biru `#1D4ED8`, Needs fixing oranye `#C2410C`, Verified hijau `#15803D`) |
| Label ID berwarna | `idtag()`, `tag()` (warna menurut awalan di `TAGC`) |
| Ikon bulat | `gdisc()` dengan glyph `g_*` |
| Lencana centang dan peringatan | `check_badge()`, `alert_badge()` |
| Menara tiga lantai (sistem yang direncanakan) | `hub(p, name="...")` |
| Piramida delapan bagian, tangga langkah, deret langkah di pojok | `pyramid()`, `stairs()`, `steps()` (nama bagian di `DOMAINS`) |

Ikon dipakai sebagai pengganti kata. Jangan menampilkan angka yang tampak seperti data nyata.

## 5. Teks di layar

Teks yang boleh muncul hanya ini:

- Subtitle narator: pil gelap `rgba(31,42,68,.9)` di tengah bawah, teks putih 38 px tebal 600, satu baris, dipotong mengikuti jeda suara. Tiap potongan tampil cukup lama untuk dibaca (sekitar 0,5 detik + 0,3 detik per kata); pemeriksaan HyperFrames memberi peringatan kalau terlalu singkat.
- Balon bicara untuk dialog: kotak putih bersudut bulat dengan ekor ke arah pembicara, teks 38 px tebal 700, paling banyak tiga baris pendek.
- Label peran atau tempat yang pendek.
- Label ID dan chip status.
- Kartu penutup: latar biru malam `#1F2A44`, satu ikon, satu kalimat inti 58 px, dan satu baris kecil 32 px yang jujur tentang isinya (misalnya "Names and places are made-up examples.").

Tanda yang dipakai:

- **Belum diputuskan:** garis putus-putus dengan lencana tanda tanya kecil. Yang sudah diputuskan digambar dengan garis utuh, boleh dengan centang hijau.
- **Usulan:** tanda yang sama, ditambah label kuning kecil "proposal" (atau "suggestion", "assumption", "example"). Usulan tidak pernah digambar seperti keputusan.
- **Angka contoh:** meteran tanpa angka, balok, titik. Angka yang boleh tampil hanya yang memang ada di dokumen sumber, atau ujung skala 0 dan 100.

Huruf: Inter, cadangan DejaVu Sans. Warna tinta utama `#1F2A44`. Tidak ada judul bagian, daftar butir, atau paragraf di layar.

## 6. Warna latar

Tiap adegan punya satu warna latar yang jelas berbeda dari adegan sebelumnya (kunci `BG` di `kit.py`): langit `#BFE3F2`, krem `#FFF4E3`, biru pucat `#E8F4FB`, toska `#1F8A8A`, cokelat meja `#E9C99A`, kuning `#FFC857` berpasangan dengan toska, hijau pucat `#EAF6F0`, biru malam `#1F2A44`.

## 7. Suara

- Suara dibuat di mesin sendiri dengan Kokoro lewat `voice.py`. Teks naskah tidak dikirim ke layanan luar.
- Teks untuk mesin suara boleh dieja lain dari subtitle supaya terbaca benar. Contoh: "Pak" ditulis "Pahk", singkatan dua huruf ditulis berspasi ("R T"), kode ditulis per huruf dan angka ("S T K zero one one"), "IDs" ditulis "I-dees".
- Narator 1,0. Suara tokoh diturunkan (lihat tabel pemeran) supaya setara dengan narator; ukur dengan ffmpeg, jangan dikira-kira.
- Belum ada musik atau suara latar. Kartu penutup sunyi.

## 8. Susunan cerita

- Satu adegan satu gagasan, 8 sampai 14 detik. Video pendek sekitar 90 sampai 100 detik (8 adegan). Video panjang boleh, asal lengkap dan mudah dipahami.
- Narator kira-kira 2,4 kata per detik. Satu kalimat narator paling banyak sekitar 25 kata.
- Paling banyak dua kalimat dialog per adegan, masing-masing di bawah 10 kata.
- Mulai dari orang dan kejadian, bukan dari definisi.
- Gambar harus menunjukkan hal yang sedang diucapkan pada detik itu.
- Tutup dengan kembali ke tempat cerita dimulai, lalu kartu penutup.

## 9. Fakta

- Setiap kalimat harus bisa ditunjuk sumbernya di dokumen proyek.
- Hal yang belum diputuskan tidak ditulis sebagai fakta. Kalau perlu muncul, pakai tanda "belum diputuskan" atau "usulan".
- Kalau sebuah gambar adalah ilustrasi penyusun dan bukan dari dokumen, katakan itu kepada pemilik proyek saat video dikirim.
