# CloudPulse — Dağıtık Sunucu Yönetim ve Otomasyon Platformu

Bu depo, proje için Flask tabanlı web paneli ve REST API başlangıç uygulamasıdır. Ekran görüntüsündeki dosya düzeni korunmuştur: `templates/`, `app.py`, `Dockerfile`, `docker-compose.yml`, `requirements.txt`. Ek olarak statik dosyalar, C# Agent başlangıcı ve yapılandırma örneği bulunur.

## Klasör yapısı

```text
CloudPulse_Full_Project/
├── templates/
│   ├── index.html
│   └── login.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── agent-dotnet/
│   ├── CloudPulseAgent.csproj
│   ├── Program.cs
│   └── README.md
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## İçerik ve mevcut durum

- Yönetici oturum açma ve oturumu kapatma.
- Sunucu envanterine sunucu ekleme/listeleme/silme API'leri.
- Agent için API anahtarı kontrolü olan heartbeat ve metrik alma uçları.
- SQLAlchemy veri modelleri: `Servers`, `PerformanceLogs`, `Alerts` karşılıkları.
- Dashboard'da envanter, son CPU/RAM/Disk değerleri ve alarm sayısı.
- Dockerfile ve Docker Compose yapılandırması.
- .NET Agent için örnek başlangıç projesi.

**Önemli:** Bu bir ilk çalışan iskelet/sürümüdür. Web terminali, SSH komut çalıştırma, Windows/Linux servislerini başlatma-durdurma, gerçek firewall kuralı değiştirme, Docker container lifecycle ve VM kontrolü henüz uygulanmamıştır. Arayüzde bu alanlar açıkça devre dışı/bilgilendirme durumundadır. Güvenlik için web API üzerinden gelişigüzel shell komutu çalıştırma eklenmemiştir.

## Yerel çalıştırma (Windows)

1. Python 3.11 veya 3.12 kurun.
2. Proje klasöründe terminal açın.
3. Sanal ortam oluşturun ve etkinleştirin:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Paketleri yükleyin:

   ```powershell
   pip install -r requirements.txt
   ```

5. `.env.example` dosyasını `.env` olarak kopyalayın. Güçlü bir `SECRET_KEY`, `ADMIN_PASSWORD` ve `AGENT_API_KEY` belirleyin.
6. Uygulamayı başlatın:

   ```powershell
   python app.py
   ```

7. Tarayıcıdan `http://127.0.0.1:5000` adresini açın.

Geliştirme varsayılanı SQLite kullanır. Üretimde `.env` içindeki `DATABASE_URL` değerini SQL Server bağlantı dizesiyle değiştirin. SQL Server için sunucuda uygun Microsoft ODBC Driver kurulu olmalıdır.

## Docker

`.env.example` dosyasını `.env` olarak kopyalayıp zorunlu değerleri değiştirin. Yalnızca uygulama servisini başlatmak için:

```bash
docker compose up --build -d cloudpulse
```

SQL Server Compose servisi `with-sqlserver` profiline bağlıdır:

```bash
docker compose --profile with-sqlserver up --build -d
```

**AWS notu:** Önceden kurduğunuz `t3.micro` yaklaşık 1 GiB RAM sınıfındadır. SQL Server container'ını aynı makinede çalıştırmak uygun değildir ve bellek yetersizliği yaratabilir. Bu EC2 üzerinde ilk aşamada uygulamayı çalıştırın; SQL Server'ı ayrı bir sunucuda veya yönetilen veritabanı hizmetinde konumlandırın. Uygulama için 5000 portunu internete doğrudan açmak yerine Nginx/HTTPS reverse proxy ve uygun AWS Security Group kuralları kullanın.

## Agent API

Agent isteklerinde `X-Agent-Key` başlığı zorunludur.

Heartbeat örneği:

```bash
curl -X POST http://SERVER:5000/api/agent/heartbeat \
  -H "Content-Type: application/json" \
  -H "X-Agent-Key: YOUR_AGENT_API_KEY" \
  -d '{"name":"Ubuntu-Node-01","host":"10.0.0.12","os":"Ubuntu 24.04"}'
```

Metrik örneği:

```bash
curl -X POST http://SERVER:5000/api/agent/metrics \
  -H "Content-Type: application/json" \
  -H "X-Agent-Key: YOUR_AGENT_API_KEY" \
  -d '{"host":"10.0.0.12","cpu_percent":24.5,"ram_percent":61.2,"disk_percent":42.0,"network_in_bytes":1200,"network_out_bytes":800}'
```

## Güvenlik yapılacakları

- Varsayılan/parola örneklerini kullanmayın; tüm secret değerlerini değiştirin.
- HTTPS, CSRF koruması, rate limiting, audit log, rol tabanlı yetkilendirme ve güvenli secret yönetimi ekleyin.
- Agent API anahtarlarını sunucu başına ayrı üretin ve döndürün.
- SSH/servis/Docker işlemlerini yalnızca izin listesi, rol kontrolü, denetim kaydı ve Agent tarafında doğrulama ile tasarlayın.
- SQL Server'ı internete açmayın; yalnızca uygulama sunucusundan erişime izin verin.

## Sonraki geliştirme sırası

1. AWS EC2 üzerinde uygulamayı HTTPS arkasında yayınlamak.
2. SQL Server bağlantısını ve migration sistemini tamamlamak.
3. C# Agent'ı gerçek CPU/RAM/Disk/Network ölçümleriyle tamamlamak.
4. Metrik geçmişi, eşik kuralları ve alarm üretimini eklemek.
5. SSH/servis/Docker modüllerini güvenli, izin kontrollü Agent komut protokolüyle geliştirmek.
