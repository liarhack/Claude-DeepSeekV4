# Claude Code x DeepSeek V4

Claude Code'un API çağrılarını DeepSeek V4 üzerinden yönlendirin.

Aynı Claude Code arayüzü, aynı beceriler, aynı iş akışı — düşük maliyetle.

---

## İçindekiler

- [Özellikler](#özellikler)
- [Hızlı Kurulum](#hızlı-kurulum)
- [Kullanım](#kullanım)
- [Proje Yapısı](#proje-yapısı)
- [Nasıl Çalışır?](#nasıl-çalışır)
- [Sorun Giderme](#sorun-giderme)
- [Kaynaklar](#kaynaklar)
- [Lisans](#lisans)

---

## Özellikler

- Mevcut arka ucunuzla (Anthropic, Vertex AI, AWS Bedrock) yan yana çalışır; çakışma yok
- Aynı Claude Code arayüzü, beceriler ve iş akışı korunur
- API anahtarı gizli girilir ve güvenli dosya izinleriyle saklanır
- Windows, Linux ve macOS desteği
- Otomatik veya manuel kurulum seçeneği

---

## Hızlı Kurulum

### Otomatik Kurulum (Önerilen)

**Linux / macOS:**

```bash
chmod +x installer/setup.sh
./installer/setup.sh
```

**Windows:**

```powershell
# Çift tıklayarak veya komut satırından:
installer\install.bat

# Alternatif:
python installer\setup.py
```

Kurulum sırasında sizden DeepSeek API anahtarı istenir. Önce [platform.deepseek.com](https://platform.deepseek.com) adresinden kaydolup bir anahtar alın (`sk-` ile başlar).

### Manuel Kurulum

Tüm adımları kendiniz yapmak isterseniz:

- **Linux / macOS:** [docs/MANUAL_INSTALL_LINUX.md](docs/MANUAL_INSTALL_LINUX.md)
- **Windows:** [docs/MANUAL_INSTALL_WINDOWS.md](docs/MANUAL_INSTALL_WINDOWS.md)

---

## Kullanım

Kurulumdan sonra DeepSeek ile çalıştırmak için:

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Bana auth, JWT ve testler içeren bir REST API yap"
```

> **Önemli:** `--bare` bayrağı gereklidir. Model adı `sonnet` veya `opus` olmalıdır (otomatik olarak DeepSeek V4 Flash'a eşlenir).

Daha pratik kullanım için alias/takma ad kurulumu dahil tüm detaylar: [docs/USAGE.md](docs/USAGE.md)

---

## Proje Yapısı

```
Claude-DeepSeekV4/
├── README.md                                 # Bu dosya
├── docs/
│   ├── USAGE.md                              # Detaylı kullanım kılavuzu
│   ├── MANUAL_INSTALL_LINUX.md               # Manuel kurulum (Linux/macOS)
│   └── MANUAL_INSTALL_WINDOWS.md             # Manuel kurulum (Windows)
├── installer/
│   ├── setup.py                              # Çapraz platform kurulum aracı (Python)
│   ├── setup.sh                              # Linux/macOS kurulum aracı (Bash)
│   └── install.bat                           # Windows başlatıcı
├── examples/
│   ├── key.env.example                       # Örnek API anahtarı dosyası
│   └── claude-deepseek-settings.json.example # Örnek ayar dosyası
├── .github/
│   ├── CONTRIBUTING.md
│   └── ISSUE_TEMPLATE/bug_report.md
├── .gitignore
├── LICENSE
└── Makefile                                  # Kısayol komutları (make install)
```

---

## Nasıl Çalışır?

Claude Code iki yapılandırma anahtarını kabul eder:

- `ANTHROPIC_BASE_URL` — API isteğinin nereye gönderileceği
- `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_API_KEY` — Kimlik doğrulama

DeepSeek, `https://api.deepseek.com/anthropic` adresinde Anthropic uyumlu bir uç nokta sunar. Bu anahtarları `--settings` ile sağlayarak, global yapılandırmaya dokunmadan tek bir `claude` çağrısını DeepSeek'e yönlendirebilirsiniz.

`--bare` bayrağı, OAuth anahtar zinciri ve otomatik algılanan sağlayıcıların (Vertex AI, AWS Bedrock) önceliği almasını engeller; bu nedenle zorunludur.

---

## Sorun Giderme

### Hala Anthropic yanıtları alıyorum

Doğrulama testini çalıştırın:

```bash
claude --bare --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --debug-file /tmp/check.log --model sonnet "test"
grep "API REQUEST" /tmp/check.log
```

| URL İçeriği | Anlamı |
|-------------|--------|
| `projects/.../publishers/anthropic` | Vertex'e bağlısınız |
| `bedrock-runtime` | AWS Bedrock üzerindesiniz |
| `/anthropic/v1/messages` | DeepSeek (doğru) |

### Auth conflict uyarısı

Claude Code hem ortam tokeni hem de OAuth girişi görüyor. Komutta `--bare` bayrağının bulunduğundan emin olun.

### --model deepseek-v4-pro reddediliyor

Claude Code model adlarını Anthropic izin listesine göre doğrular. `sonnet` veya `opus` kullanın; DeepSeek bunu sunucu tarafında kendi modeline eşler.

Daha fazla çözüm için: [docs/USAGE.md](docs/USAGE.md)

---

## Kaynaklar

| Kaynak | Link |
|--------|------|
| DeepSeek API Dokümantasyonu | [api-docs.deepseek.com](https://api-docs.deepseek.com) |
| DeepSeek Fiyatlandırma | [api-docs.deepseek.com/models-pricing](https://api-docs.deepseek.com/models-pricing) |
| Claude Code Dokümantasyonu | [docs.anthropic.com/claude/docs/claude-code](https://docs.anthropic.com/claude/docs/claude-code) |

---

## Lisans

MIT Lisansı — detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

[@Liarhack](https://tahribat.com/@Liarhack) tarafından Tahribat.com üyeleri için yapılmıştır.