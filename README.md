# Simulasi Distributed Tracing: Bottleneck Latency & Cascading Failure

Prototype ringan berbasis **Node.js (Express)**, **OpenTelemetry**, dan **Jaeger UI** untuk membuktikan bagaimana *Distributed Tracing* melacak **network/database latency bottleneck** dan **cascading failure** lintas layanan terdistribusi yang sulit dideteksi lewat log biasa.

> **100% Jalan Tanpa Docker!** Project ini sudah dilengkapi binary standalone **Jaeger All-in-One untuk Windows** di dalam folder `bin/`, sehingga seluruh 3 microservice + Jaeger UI bisa langsung dijalankan hanya dengan satu perintah `npm start`. *(Tersedia juga `docker-compose.yml` jika sewaktu-waktu ingin dijalankan via Docker).*

---

## 🎯 Inti Masalah yang Dibuktikan

Pada arsitektur microservices, satu aksi pengguna (seperti *Checkout*) melewati banyak layanan:

$$\text{User} \rightarrow \text{Service A (API Gateway)} \rightarrow \text{Service B (Order Service)} \rightarrow \text{Service C (Payment / Database)}$$

1. **Masalah pada Log Biasa (Traditional Logging)**:
   - Saat response lambat (`> 2 detik`), log di **Service A** hanya mencatat `GET /api/checkout took 2065ms`. Engineer tidak tahu apakah kelambatan terjadi di jaringan `A -> B`, proses validasi di `Service B`, atau query database di `Service C`.
   - Saat terjadi **Cascading Failure** (Service C gagal karena *DB connection pool exhausted*), Service B ikut gagal (`502 Bad Gateway`), dan Service A menampilkan error ke user. Log di Service A hanya menyalahkan Service B tanpa tahu akar masalah (*root cause*) ada di Service C.
   - Saat terjadi **Cascading Timeout**, Service B memutus koneksi setelah `1000ms` (`504 Gateway Timeout`), padahal Service C masih lanjut memproses transaksi di background sampai `2500ms` (*Ghost/Orphaned Transaction*).

2. **Solusi dengan OpenTelemetry & Jaeger Waterfall Trace**:
   - Setiap request diberi **`traceparent` header (`traceId` & `spanId`)** yang diteruskan secara otomatis dari `Service A -> Service B -> Service C`.
   - Di **Jaeger UI**, seluruh perjalanan request divisualisasikan dalam bentuk **Waterfall Diagram** end-to-end, sehingga terlihat persis di mikroservis dan fungsi (*span*) mana waktu habis atau koneksi putus.

---

## 🏗️ Arsitektur & Port Layanan

| Komponen | Peran | Port | Endpoint Utama |
| :--- | :--- | :--- | :--- |
| **Service A** (`src/service-a.js`) | API Gateway & Web Simulator UI | `3001` | `http://localhost:3001` & `GET /api/checkout` |
| **Service B** (`src/service-b.js`) | Order Service (Orchestrator) | `3002` | `GET http://localhost:3002/orders/create` |
| **Service C** (`src/service-c.js`) | Payment & Database Service | `3003` | `GET http://localhost:3003/payments/charge` |
| **Jaeger All-in-One** (`bin/...`) | OTLP Collector & Jaeger Web UI | `16686` / `4318` | `http://localhost:16686` (UI) & `:4318` (OTLP HTTP) |

---

## 🚀 Cara Menjalankan di Laptop Baru (Tanpa Docker — Windows)

### Prasyarat
- Sudah terinstall **Node.js** (v18+ / v20+ / v22).
- **Tidak perlu Docker**, tidak perlu database PostgreSQL, dan tidak perlu konfigurasi environment variable manual.

### 1. Clone Repository & Install Dependencies
```bash
git clone https://github.com/atiohaidar/simulasi-distributed-tracing-bottleneck-latency.git
cd simulasi-distributed-tracing-bottleneck-latency
npm install
```

### 2. Download Binary Jaeger Otomatis (Hanya Sekali di Laptop Baru)
Karena file binary Jaeger (~77MB) tidak ikut di-commit ke Git, jalankan perintah ini satu kali untuk mengunduh `jaeger-all-in-one.exe` otomatis ke folder `bin/`:
```bash
npm run setup:jaeger
```

### 3. Jalankan Semua Layanan Sekaligus (Jaeger + Service A, B, C)
```bash
npm start
```
*(Jika muncul pop-up **Windows Security / Firewall** untuk `jaeger-all-in-one.exe` atau `Node.js`, klik **Allow**).*

Perintah di atas menggunakan `concurrently` untuk menyalakan:
- **Jaeger UI & OTLP Collector** di `http://localhost:16686`
- **Service A (API Gateway + Dashboard Simulasi)** di `http://localhost:3001`
- **Service B (Order Service)** di `http://localhost:3002`
- **Service C (Payment & DB Service)** di `http://localhost:3003`

### 4. Buka Dashboard Simulasi Interaktif
Buka browser ke:
👉 **[http://localhost:3001](http://localhost:3001)**

Di halaman tersebut terdapat **4 tombol skenario simulasi**, perbandingan *Log Biasa vs OpenTelemetry*, serta tombol langsung (**"Buka Waterfall di Jaeger UI ↗"**) yang mengarah ke `http://localhost:16686/trace/<traceId>`.

### 5. (Alternatif) Jalankan Traffic Generator via Terminal
Jika ingin langsung menembakkan ke-4 skenario lewat CLI untuk mengisi data di Jaeger UI:
```bash
npm run simulate
```

---

## 💻 Cara Menjalankan di Laptop Lain (macOS / Linux / Docker / Copy Folder)

- **Via Copy Folder / Flashdisk (Sesama Windows)**:
  1. Copy seluruh folder project ke laptop tujuan (folder `node_modules/` boleh tidak ikut dicopy, tapi folder `bin/` ikut dicopy agar tidak perlu download Jaeger lagi).
  2. Jalankan `npm install` (jika `node_modules/` tidak dicopy), lalu langsung `npm start`.
- **Via Docker (Windows / macOS / Linux)**:
  ```bash
  docker-compose up --build
  ```
- **macOS / Linux (Tanpa Docker)**:
  1. Download binary Jaeger sesuai OS dari [Jaeger Releases](https://github.com/jaegertracing/jaeger/releases) dan jalankan dengan flag `--collector.otlp.enabled=true`.
  2. Jalankan ketiga microservice Node.js:
     ```bash
     npm install
     npm run start:services
     ```

---

## 🧪 Penjelasan 4 Skenario Simulasi untuk Demo

### Skenario 1: Normal Flow (`GET /api/checkout?mode=normal`)
- **Apa yang terjadi**: Service A memanggil Service B, lalu Service B memanggil Service C. Semua query DB dan payment gateway berjalan cepat.
- **Tampilan di Jaeger**: Total durasi sekitar `~60-90ms`, terdiri dari 7 span yang rapi dan seluruhnya hijau/sukses.

### Skenario 2: Latency Bottleneck (`GET /api/checkout?mode=latency&delay=2000`)
- **Apa yang terjadi**: Pada **Service C**, span `payment.gateway: authorize_and_capture` sengaja diberi `sleep(2000)` untuk mensimulasikan *table lock* atau *slow payment gateway*.
- **Tampilan di Jaeger**: Waterfall bar menunjukkan dengan sangat kontras bahwa >95% waktu total (`~2070ms`) dihabiskan tepat pada span `payment.gateway: authorize_and_capture` di dalam `service-c-payment-db`.

### Skenario 3: Cascading Failure (`GET /api/checkout?mode=error`)
- **Apa yang terjadi**: Pada **Service C**, dilemparkan fatal exception `FATAL_DB_CONNECTION_RESET: Connection pool exhausted` (`HTTP 500`). Kegagalan ini merambat ke **Service B** (`HTTP 502`) dan naik ke **Service A** (`HTTP 502`).
- **Tampilan di Jaeger**: Ketiga service memiliki tanda merah `error=true`, tetapi saat di-klik pada span paling ujung (`service-c-payment-db`), terdapat log stack trace `ROOT_CAUSE_EXCEPTION` yang membuktikan akar masalah berada di Service C.

### Skenario 4: Cascading Timeout (`GET /api/checkout?mode=timeout&delay=2500&timeout=1000`)
- **Apa yang terjadi**: **Service C** mengalami delay `2500ms`, namun **Service B** memiliki batas timeout `1000ms`. Pada detik ke-1, Service B memutus koneksi dan mengembalikan `504 Gateway Timeout` ke Service A, sementara Service C masih terus jalan di background sampai detik ke-2.5.
- **Tampilan di Jaeger**: Terlihat jelas bar `service-a` dan `service-b` berhenti di `~1000ms` dengan status error timeout, sedangkan bar `service-c` terus memanjang sendirian hingga `~2500ms`. Fenomena *orphaned request* seperti ini hampir mustahil dibuktikan hanya dengan log biasa.
