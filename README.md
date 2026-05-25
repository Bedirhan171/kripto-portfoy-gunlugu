# Crypto Trade Tracker 📈

Kaldıraçlı işlemlerin, spesifik coinlerin ve genel portföy PnL durumlarının teknik analiz notlarıyla birlikte takip edilmesini sağlayan bir web platformu. Kullanıcılar açtıkları/kapattıkları pozisyonları kaydedebilir, gerçekleşen kâr/zarar değerlerini görebilir ve her işleme teknik analiz notu ile bağlam ekleyebilir. Hedef; dağınık not defteri veya Excel tablolarının yerini, kullanıcı bazlı kimlik doğrulama ile korunan merkezi bir işlem günlüğüyle doldurmaktır.

---

## 🚀 Kurulum

## Demo video icin "https://drive.google.com/file/d/1522VqTiuLR7fBUR8ztHye1NbU865qGKS/view?usp=sharing"


### 1. Sanal Ortam Oluştur ve Aktifleştir

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Bağımlılıkları Yükle

```bash
pip install -r requirements.txt
```

### 3. Ortam Değişkenlerini Ayarla

`.env.example` dosyasını `.env` olarak kopyala ve değerleri düzenle:

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

`.env` içinde en az `SECRET_KEY` değerini değiştir:

```
SECRET_KEY=gercekten-rastgele-bir-deger-yaz
DATABASE_URL=sqlite:///crypto_tracker.db
FLASK_ENV=development
```

### 4. Veritabanını Başlat

```bash
flask db init       # İlk kurulumda bir kez çalıştır
flask db migrate -m "initial"
flask db upgrade
```

---

## 🛠️ Geliştirme Komutları

| Komut | Açıklama |
|---|---|
| `flask run` | Geliştirme sunucusunu başlatır (http://127.0.0.1:5000) |
| `flask db migrate -m "aciklama"` | Yeni migration dosyası oluşturur |
| `flask db upgrade` | Bekleyen migrationları veritabanına uygular |
| `flask db downgrade` | Son migration'ı geri alır |
| `pytest` | Tüm testleri çalıştırır |
| `pytest -v` | Testleri ayrıntılı çıktıyla çalıştırır |

---

## 🧱 Kullanılan Teknolojiler

| Paket | Amaç |
|---|---|
| **Flask 3.x** | Web framework — application factory + blueprint mimarisi |
| **Flask-SQLAlchemy** | ORM — veritabanı modelleri |
| **Flask-Migrate** | Alembic tabanlı veritabanı şema migrationları |
| **Flask-Login** | Oturum yönetimi ve kullanıcı kimlik doğrulama |
| **Flask-WTF** | Form doğrulama ve CSRF koruması |
| **python-dotenv** | `.env` dosyasından ortam değişkeni yükleme |

**Veritabanı:** Geliştirmede SQLite, üretimde PostgreSQL (planlı)  
**Test:** pytest

---

## 📁 Proje Yapısı

```
finalproje/
├── app/
│   ├── __init__.py      ← Application factory (create_app)
│   ├── models.py        ← SQLAlchemy modelleri
│   ├── main/            ← Ana blueprint (dashboard, portföy)
│   ├── auth/            ← Auth blueprint (kayıt, giriş, çıkış)
│   ├── templates/       ← Jinja2 şablonları
│   └── static/          ← CSS, JS, görseller
├── migrations/          ← Alembic migration dosyaları
├── tests/               ← pytest test dosyaları
├── docs/                ← Geliştirme notları ve AI günlüğü
├── config.py            ← Config sınıfları
├── run.py               ← Uygulama başlatıcı
├── .env.example         ← Ortam değişkeni şablonu
└── requirements.txt
```

---

## 📓 AI Geliştirme Günlüğü

Bu proje, yapay zeka destekli (AI-assisted / vibe coding) bir süreçle geliştirilmektedir.
Her oturumda yapılan teknik işlemler, kullanılan promptlar ve karşılaşılan hatalar
[`docs/ai-gunlugu.md`](docs/ai-gunlugu.md) dosyasında belgelenmektedir.

Günlük iki kısımdan oluşur:
- **Ajan tarafından doldurulan:** teknik özet, plan, hatalar
- **Geliştirici tarafından doldurulan:** kişisel yorumlar, sorgulamalar, öğrenimler

---

## ⚠️ Notlar

- `.env` dosyasını **asla** Git'e ekleme. `.gitignore` tarafından zaten hariç tutulmuştur.
- `instance/` klasörü Flask tarafından otomatik oluşturulur, commit etme.
- `SECRET_KEY` değerini tahmin edilemez bir string ile değiştirmeden uygulamayı canlıya alma.
