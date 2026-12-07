Proje Adı: AWS Bulut Tabanlı Dağıtık Sunucu Yönetim ve Otomasyon Platformu
Hazırlayan: 2516601030
Bölüm: Bulut Bilişim Operatörlüğü

1. PROJE ÖZETİ
 
Bu proje; veri merkezleri, bulut altyapıları ve yerel ağlarda (On-Premise) bulunan fiziksel ve sanal sunucuların AWS (Amazon Web Services) üzerinde barındırılan merkezi bir Web Yönetim Paneli aracılığıyla izlenmesini, yönetilmesini ve güvenliğinin sağlanmasını amaçlayan bulut yerleşik (Cloud-Native) bir yönetim platformudur. 
Proje; Proxmox VE, Portainer, Datadog ve Zabbix gibi kurumsal izleme ve yönetim platformlarının sunduğu yetenekleri C# Ajan (Agent) Mimarisi, REST API, MS SQL Server ve AWS Bulut Altyapısı bileşenleriyle uçtan uca hayata geçirmeyi hedefler.

2. PROBLEM TANIMI VE PROJENİN AMACI
2.1. Problem Tanımı

Çoklu sunucu barındıran altyapılarda sunucuların kaynak kullanımlarını (CPU, RAM, Disk, Ağ) ayrı ayrı izlemek, servisleri (SSH, Docker, Windows/Linux Servisleri) farklı araçlar üzerinden yönetmek ve ağ güvenlik kurallarını elle yapılandırmak zaman kaybına ve yönetim karmaşasına yol açmaktadır.

2.2. Projenin Amacı
•	Merkezi Bulut Yönetimi: AWS EC2 üzerinde çalışan Web Arayüzü ile tüm fiziksel ve sanal sunucuları tek ekrandan kontrol etmek. 
•	Ajan (Agent) Mimarisi: Yönetilecek uzak sunucularda çalışan hafif C# konsol/servis ajanları ile anlık sistem metriklerini (CPU, RAM, Disk, Ağ) toplayıp bulut ortamına aktarmak. 
•	Web Tabanlı Terminal ve Servis Yönetimi: Tarayıcı üzerinden SSH bağlantısı kurarak sunucularda komut çalıştırmak, servisleri ve süreçleri yönetmek. 
•	Gelişmiş İzleme ve Alarm: Metrikleri zaman serisi grafiklerine dökerek kritik eşik aşımlarında ve sunucu kesintilerinde anlık uyarı üretmek. 
•	Ağ ve Güvenlik Otomasyonu: Güvenlik duvarı (Firewall) kurallarını, port açma/kapatma ve IP engelleme işlemlerini uzaktan yönetmek. 
•	Konteyner Mimarisi (Docker & VM): Docker container'larının yaşam döngüsünü (başlat/durdur/log izle) ve sanal makineleri kontrol etmek. 



3. SİSTEM MİMARİSİ VE TEKNOLOJİ YIĞINI (TECH STACK)
3.1. Kullanılan Teknolojiler

•	Bulut Altyapısı: AWS EC2— Ubuntu / Windows Server. 
•	Merkezi Web Arayüzü (Dashboard): HTML5, CSS3, JavaScript / Blazor / React. 
•	Backend & API Katmanı: C# ASP.NET Core Web API. 
•	Ajan Yazılımı (Remote Agent): C# .NET Core Console Application / Background Service. 
•	Veritabanı: MS SQL Server (CloudPulseDB). 
•	Protokoller & İletişim: REST API (JSON / HTTP POST), SSH, Websocket (Canlı veri akışı), ICMP Ping. 

3.2. Mimari Çalışma Şeması

1)   Ajan Katmanı: Yönetilen fiziksel/sanal sunucularda çalışan C# Ajanı, sistem sayaçlarını  okur ve metrikleri hazırlayarak AWS EC2'deki API'ye düzenli aralıklarla POST eder. 
2)   Bulut Veri Katmanı (AWS EC2 & SQL): AWS üzerindeki API gelen metrikleri doğrular ve MS SQL Server veritabanındaki tablolara (Servers, PerformanceLogs, Alerts) işler. 
3)  Yönetim Katmanı: Sistem yöneticisi web arayüzüne bağlanarak sunucuların durumunu canlı izler, grafikler üzerinden analiz yapar ve SSH/API aracılığıyla sunuculara komut gönderir.

4. MODÜLER GELİŞTİRME YOL HARİTASI 

V1 — Server Management (AWS Tabanlı Web Envanter Yönetimi) 
 V2 — Server Access & Management (Web SSH & Servis Kontrolü)
V3 — Monitoring & Alerting (Canlı İzleme ve Uyarı Sistemi) 
V4 — Network & Security (Güvenlik Duvarı & Ağ Yönetimi) 
V5 — Docker & Virtualization (Konteyner & VM Yönetimi)  

2. SQL Server bağlantısını ve migration sistemini tamamlamak.
3. C# Agent'ı gerçek CPU/RAM/Disk/Network ölçümleriyle tamamlamak.
4. Metrik geçmişi, eşik kuralları ve alarm üretimini eklemek.
5. SSH/servis/Docker modüllerini güvenli, izin kontrollü Agent komut protokolüyle geliştirmek.
