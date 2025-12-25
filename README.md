<p align="center">
  <img src="https://raw.githubusercontent.com/williamu04/peertopeer/main/peer/static/favicon.ico" alt="P2P Messaging Logo" width="80" height="80">
</p>

<h1 align="center">P2P Messaging System</h1>

<p align="center">
  <strong>Distributed Peer-to-Peer Real-time Messaging with End-to-End Encryption</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/SocketIO-010101?style=for-the-badge&logo=socket.io&logoColor=white" alt="SocketIO">
  <img src="https://img.shields.io/badge/RabbitMQ-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white" alt="RabbitMQ">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Fernet--AES--128--CBC-Encrypted-00C853?style=flat-square" alt="Encryption">
  <img src="https://img.shields.io/badge/PBKDF2--HMAC--SHA256-Key%20Derivation-FF5722?style=flat-square" alt="PBKDF2">
  <img src="https://img.shields.io/badge/Real--time-WebSocket-2196F3?style=flat-square" alt="Real-time">
</p>

## Daftar Isi

- [Tentang Proyek](#tentang-proyek)
- [Fitur](#fitur)
- [Teknologi yang Digunakan](#teknologi-yang-digunakan)
- [Instalasi dan Setup](#instalasi-dan-setup)
  - [Menggunakan Docker](#menggunakan-docker-recommended)
  - [Tanpa Docker](#tanpa-docker-manual-setup)
- [Cara Penggunaan](#cara-penggunaan)
- [Struktur Proyek](#struktur-proyek)
- [Keamanan](#keamanan)
- [SocketIO Events](#socketio-events)
- [Troubleshooting](#troubleshooting)

---

## Tentang Proyek

**P2P Messaging System** adalah aplikasi messaging real-time yang menerapkan arsitektur peer-to-peer terdistribusi dengan komunikasi asinkron melalui message broker. Aplikasi ini mengutamakan keamanan komunikasi dengan implementasi enkripsi end-to-end menggunakan algoritma **Fernet (AES-128-CBC)** dengan key derivation **PBKDF2-HMAC-SHA256**.

Pesan yang dikirim antar peer dienkripsi di sisi client sebelum dikirim ke RabbitMQ, dan hanya dapat didekripsi oleh peer lain yang memiliki shared secret yang sama. RabbitMQ bertindak sebagai message broker yang tidak dapat membaca isi pesan.

---

## Fitur

| Fitur | Deskripsi |
|-------|-----------|
| **Real-time Messaging** | Komunikasi instan menggunakan WebSocket tanpa perlu refresh halaman |
| **End-to-End Encryption** | Pesan dienkripsi dengan Fernet, message broker tidak dapat membaca isi pesan |
| **Asynchronous Communication** | Peer-to-peer communication melalui RabbitMQ message broker |
| **Distributed Architecture** | Multiple independent peer nodes berkomunikasi secara terdesentralisasi |
| **Message Persistence** | Riwayat pesan disimpan di MySQL database |
| **SocketIO Integration** | Real-time bidirectional communication dengan Web Browsers |
| **Connection Health Checks** | Automatic reconnection dan retry logic |
| **Peer Discovery** | Daftar peer yang sedang aktif dan online |
| **Responsive Design** | Tampilan responsif untuk desktop, tablet, dan mobile |
| **Multi-Container Orchestration** | Docker Compose untuk deployment yang mudah |

---

### Alur Komunikasi

1. **Peer A** membuat pesan dan mengenkripsi dengan Fernet (AES-128-CBC)
2. Pesan terenkripsi dikirim melalui WebSocket ke **Peer A's Flask App**
3. **Peer A** mempublikasikan pesan terenkripsi ke **RabbitMQ**
4. **RabbitMQ** mengirim pesan terenkripsi ke **Peer B's Consumer**
5. **Peer B** menerima pesan terenkripsi dan mendekripsi menggunakan shared key
6. **Peer B** mengirimkan pesan ke user melalui **WebSocket**
7. Message broker tidak pernah melihat plaintext pesan

---

## Teknologi yang Digunakan

### Backend
| Teknologi | Versi | Deskripsi |
|-----------|-------|-----------|
| Python | 3.10+ | Bahasa pemrograman utama |
| Flask | 3.1.2 | Framework web lightweight |
| Flask-SocketIO | 5.5.1 | Real-time communication via WebSocket |
| SQLAlchemy | 2.0.44 | ORM untuk database operations |
| Cryptography | 46.0.3 | Library kriptografi untuk Fernet |
| Pika | 1.3.2 | Python client untuk RabbitMQ |
| Uvicorn | - | ASGI server |

### Infrastructure
| Teknologi | Deskripsi |
|-----------|-----------|
| RabbitMQ | Message broker untuk asynchronous communication |
| MySQL | Relational database untuk message persistence |
| Docker | Containerization untuk deployment |
| Docker Compose | Multi-container orchestration |

### Frontend
| Teknologi | Deskripsi |
|-----------|-----------|
| HTML5 | Struktur halaman |
| CSS3 | Styling halaman |
| JavaScript (ES6+) | Logika client-side |
| Socket.IO Client | Koneksi WebSocket ke server |

---

## Instalasi dan Setup

### Prasyarat

- Python 3.10 atau lebih baru
- Docker & Docker Compose (untuk setup dengan Docker)
- Git
- (Optional) MySQL Server dan RabbitMQ untuk setup manual

---

### Menggunakan Docker (Recommended)

**1. Clone repository**

```bash
git clone https://github.com/williamu04/peertopeer.git
cd peertopeer
```

**2. Jalankan dengan Docker Compose**

```bash
docker-compose up -d
```

**3. Verifikasi services berjalan**

```bash
docker-compose ps
```

**4. Akses aplikasi**

- **Peer1**: [http://localhost:5001](http://localhost:5001)
- **Peer2**: [http://localhost:5002](http://localhost:5002)
- **RabbitMQ Dashboard**: [http://localhost:15672](http://localhost:15672)
  - Username: `admin`
  - Password: `admin123`

**5. Melihat logs**

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f peer1
docker-compose logs -f rabbitmq
docker-compose logs -f mysql_p2p_db
```

**6. Menghentikan aplikasi**

```bash
docker-compose down
```

**7. Reset services (hapus data)**

```bash
docker-compose down -v
docker-compose up -d
```

---

### Tanpa Docker (Manual Setup)

**1. Clone repository**

```bash
git clone https://github.com/williamu04/peertopeer.git
cd peertopeer
```

**2. Install MySQL Server**

```bash
# macOS
brew install mysql

# Ubuntu/Debian
sudo apt-get install mysql-server

# Windows
# Download dari https://dev.mysql.com/downloads/mysql/
```

**3. Start MySQL**

```bash
mysql.server start  # macOS
sudo systemctl start mysql  # Linux
```

**4. Initialize Database**

```bash
mysql -u root < mysql_init.sql
```

**5. Install RabbitMQ**

```bash
# macOS
brew install rabbitmq

# Ubuntu/Debian
sudo apt-get install rabbitmq-server

# Windows
# Download dari https://www.rabbitmq.com/install-windows.html
```

**6. Start RabbitMQ**

```bash
rabbitmq-server  # atau daemon
```

**7. Install Python dependencies**

```bash
cd peer
pip install -r requirements.txt
```

**8. Set environment variables**

```bash
export PEER_NAME=Peer1
export PEER_ID=peer1
export FLASK_PORT=5001
export RABBITMQ_HOST=localhost
export MYSQL_HOST=localhost
export ENCRYPTION_KEY=p2p_messaging_default_secret_key_2025
```

**9. Jalankan aplikasi**

```bash
python peer/main.py
```

**10. Akses aplikasi**

Buka browser dan akses: [http://localhost:5001](http://localhost:5001)

---

## Cara Penggunaan

### 1. Menjalankan Multiple Peers

**Terminal 1 (Peer1 port 5001):**
```bash
export PEER_NAME=Peer1
export PEER_ID=peer1
export FLASK_PORT=5001
cd peer
python main.py
```

**Terminal 2 (Peer2 port 5002):**
```bash
export PEER_NAME=Peer2
export PEER_ID=peer2
export FLASK_PORT=5002
cd peer
python main.py
```

### 2. Mengirim Pesan Antar Peer

1. Buka [http://localhost:5001](http://localhost:5001) di tab pertama
2. Buka [http://localhost:5002](http://localhost:5002) di tab kedua
3. Ketik pesan di salah satu peer
4. Pesan akan terenkripsi dan dikirim ke peer lain melalui RabbitMQ
5. Peer penerima akan mendekripsi dan menampilkan pesan

### 3. Melihat Message Flow

```bash
# Terminal 3 - Monitor RabbitMQ
docker-compose logs -f rabbitmq

# Terminal 4 - Monitor MySQL
docker-compose logs -f mysql_p2p_db

# Terminal 5 - Monitor Peer1
docker-compose logs -f peer1

# Terminal 6 - Monitor Peer2
docker-compose logs -f peer2
```

---

## Struktur Proyek

```
peertopeer/
├── docker-compose.yaml          # Docker Compose configuration
├── mysql_init.sql               # Database initialization script
├── .gitignore                   # Git ignore file
├── peer/                         # Peer application
│   ├── main.py                  # Application entry point
│   ├── dockerfile               # Docker image definition
│   ├── requirements.txt          # Python dependencies
│   ├── config/
│   │   └── settings.py          # Configuration management
│   ├── core/
│   │   └── crypto.py            # Encryption/decryption logic
│   ├── database/
│   │   ├── models.py            # SQLAlchemy database models
│   │   └── operations.py        # Database operations
│   ├── infrastructure/
│   │   ├── rabbitmq_consumer.py # RabbitMQ consumer (background worker)
│   │   ├── rabbitmq_publisher.py # RabbitMQ publisher
│   │   └── socketio_handlers.py # WebSocket event handlers
│   ├── templates/
│   │   └── index.html           # Web UI template
│   └── static/
│       └── (CSS, JS, favicon)   # Static assets
└── README.md                    # Project documentation
```

---

## Keamanan

### Enkripsi End-to-End

P2P Messaging System menggunakan **Fernet Symmetric Encryption** untuk keamanan:

| Komponen | Algoritma/Metode |
|----------|------------------|
| Key Derivation | PBKDF2-HMAC-SHA256 dengan 480,000 iterasi |
| Encryption | Fernet (AES-128-CBC) |
| Authentication | HMAC-SHA256 (built-in Fernet) |
| IV/Nonce | 16 bytes random salt per cipher |
| Encoding | Base64 untuk transmission |

### Bagaimana Cara Kerjanya?

1. **Key Derivation**: Setiap peer menurunkan encryption key dari shared secret menggunakan PBKDF2-HMAC-SHA256
2. **Encryption**: Pesan JSON dienkripsi dengan Fernet cipher
3. **Base64 Encoding**: Ciphertext di-encode ke base64 untuk transmission
4. **Message Publishing**: Hanya ciphertext yang dikirim ke RabbitMQ
5. **Peer Reception**: Peer penerima menerima ciphertext dari RabbitMQ
6. **Decryption**: Client mendekripsi menggunakan kunci yang sama
7. **Display**: Plaintext pesan ditampilkan ke user

### Keamanan RabbitMQ

- Message broker **tidak menyimpan** plaintext pesan
- Broker **tidak dapat membaca** isi pesan (hanya melihat ciphertext)
- Broker hanya bertindak sebagai **relay** untuk meneruskan pesan terenkripsi
- Pesan otomatis dihapus setelah diterima consumer

### Production Security Checklist

- [ ] Ganti `ENCRYPTION_KEY` dengan secret yang kuat dan random
- [ ] Ubah MySQL root password dan credentials
- [ ] Ubah RabbitMQ default credentials
- [ ] Aktifkan TLS/SSL untuk RabbitMQ AMQP connections
- [ ] Aktifkan HTTPS untuk Flask applications
- [ ] Implementasi API authentication (JWT/OAuth)
- [ ] Setup network policies untuk restrict inter-service communication
- [ ] Aktifkan Docker secrets management
- [ ] Setup comprehensive logging dan monitoring
- [ ] Regular security updates untuk dependencies

---

## SocketIO Events

### Client to Server Events

| Event | Payload | Deskripsi |
|-------|---------|-----------|
| `send_message` | `{content: string}` | Kirim pesan terenkripsi |
| `typing` | `{is_typing: boolean}` | Indikator sedang mengetik |
| `disconnect` | - | Disconnect dari server |

**Contoh:**
```javascript
socket.emit('send_message', {
  content: encryptedMessage
});

socket.emit('typing', {
  is_typing: true
});
```

### Server to Client Events

| Event | Payload | Deskripsi |
|-------|---------|-----------|
| `connect` | - | Peer berhasil terhubung |
| `message` | `{sender: string, content: string, timestamp: string}` | Pesan diterima |
| `peer_list` | `{peers: array}` | Daftar peer yang online |
| `typing` | `{peer_name: string, is_typing: boolean}` | Indikator peer mengetik |
| `disconnect` | - | Peer terputus dari server |

**Contoh:**
```javascript
socket.on('message', (data) => {
  const decrypted = cryptoManager.decrypt(data.content);
  console.log(`${data.sender}: ${decrypted}`);
});

socket.on('peer_list', (data) => {
  console.log('Online peers:', data.peers);
});
```

---

## Database Schema

### messages table
```sql
CREATE TABLE messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id VARCHAR(50) NOT NULL,
    recipient_id VARCHAR(50),
    encrypted_content LONGTEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX (sender_id),
    INDEX (recipient_id),
    INDEX (timestamp)
);
```

### peers table
```sql
CREATE TABLE peers (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    last_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'online'
);
```

---

## Troubleshooting

### MySQL Connection Failed

**Error:**
```
[peer1] Database connection attempt 1/5 failed: Can't connect to MySQL server
```

**Solusi:**
```bash
# Check MySQL status
docker-compose ps mysql_p2p_db

# Check MySQL logs
docker-compose logs mysql_p2p_db

# Restart MySQL
docker-compose restart mysql_p2p_db

# Manual verification
docker exec mysql_p2p_db mysqladmin ping -u root -proot_password_2025
```

### RabbitMQ Connection Failed

**Error:**
```
[peer1] Retrying RabbitMQ publisher connection (1/5)...
```

**Solusi:**
```bash
# Check RabbitMQ status
docker-compose ps rabbitmq_server

# Check RabbitMQ logs
docker-compose logs rabbitmq_server

# Restart RabbitMQ
docker-compose restart rabbitmq_server

# Manual verification
docker exec rabbitmq_server rabbitmq-diagnostics ping
```

### Peer Application Won't Start

**Solusi:**
```bash
# View detailed logs
docker-compose logs peer1 -f

# Rebuild images
docker-compose build --no-cache

# Fresh restart
docker-compose down -v
docker-compose up -d
```

### Messages Not Being Received

**Debug steps:**
```bash
# 1. Check RabbitMQ queue
docker exec rabbitmq_server rabbitmqctl list_queues

# 2. Check consumer is running
docker-compose logs peer2 | grep "consumer"

# 3. Verify encryption key is same
# Check docker-compose.yaml for matching ENCRYPTION_KEY

# 4. Check database
docker exec mysql_p2p_db mysql -u p2p_user -p p2p_messaging -e "SELECT * FROM messages;"
```

### Reset Everything

```bash
# Stop and remove all containers, volumes, networks
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Fresh start
docker-compose up -d --build

# Check status
docker-compose ps
```

---

## Performance Tips

### Database Optimization

```sql
-- Add indexes untuk faster queries
CREATE INDEX idx_sender_timestamp ON messages(sender_id, timestamp DESC);
CREATE INDEX idx_recipient_timestamp ON messages(recipient_id, timestamp DESC);
```

### RabbitMQ Optimization

- Adjust `prefetch_count` untuk load distribution
- Monitor queue depth: `rabbitmqctl list_queues`
- Configure connection pooling

### Scaling Peers

**Tambah Peer3 ke docker-compose.yaml:**

```yaml
peer3:
  build:
    context: ./peer
    dockerfile: dockerfile
  container_name: peer3
  environment:
    PEER_NAME: Peer3
    PEER_ID: peer3
    FLASK_PORT: 5003
    RABBITMQ_HOST: rabbitmq
    # ... (copy env vars lain)
  ports:
    - "5003:5003"
  depends_on:
    mysql:
      condition: service_healthy
    rabbitmq:
      condition: service_healthy
  networks:
    - p2p_network
```

---

## Development

### Running Tests

```bash
cd peer
python -m pytest tests/ -v
```

### Code Style

```bash
# Format code
python -m black .

# Lint
python -m pylint app/
```

### Local Development dengan Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

pip install -r peer/requirements.txt
cd peer
python main.py
```

---

## Kontribusi

Kontribusi sangat diterima! Silakan:

1. **Fork** repository ini
2. **Buat** feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** changes Anda (`git commit -m 'Add amazing feature'`)
4. **Push** ke branch (`git push origin feature/amazing-feature`)
5. **Buka** Pull Request

---

## Lisensi

Proyek ini dibuat untuk keperluan pembelajaran dan riset tentang sistem terdistribusi.

---

<p align="center">
  Made with ❤️ for Distributed Systems Education
</p>
