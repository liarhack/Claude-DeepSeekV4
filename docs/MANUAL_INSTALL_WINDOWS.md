# Manuel Kurulum — Windows

Claude Code'un API çağrılarını **Anthropic yerine DeepSeek V4** üzerinden yönlendirme rehberi — aynı Claude Code arayüzü, aynı beceriler, aynı iş akışı.

Bu rehber **PowerShell** komutlarını kullanır. Komut İstemi'ni (cmd) değil PowerShell kullanın.

> Linux / macOS kullanıyorsanız: [MANUAL_INSTALL_LINUX.md](MANUAL_INSTALL_LINUX.md)

---

## Kurulum (5 dakika)

### 1. DeepSeek API anahtarı alın

1. [https://platform.deepseek.com](https://platform.deepseek.com) adresine gidin
2. Kaydolun
3. Bir API anahtarı oluşturun ve değeri kopyalayın (`sk-` ile başlar)

### 2. Anahtarı yerel olarak kaydedin

```powershell
# Yapılandırma dizinini oluşturun
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.config\mg-deepseek"

# API anahtarını dosyaya kaydedin
Set-Content -Path "$env:USERPROFILE\.config\mg-deepseek\key.env" `
  -Value 'export DEEPSEEK_API_KEY="sk-anahtarınız-buraya"'
```

> **Not:** Windows'ta `export` ifadesi çalışmaz. API anahtarı doğrudan ayar dosyasına gömülecektir (aşağıdaki 3. adıma bakın). `key.env` dosyası yalnızca referans/yedek amacıyla tutulur.

### 3. Claude Code ayar geçersiz kılma dosyasını oluşturun

Çoğu Claude Code kurulumunda zaten bir yapılandırma vardır (Anthropic OAuth girişi, Vertex AI, AWS Bedrock veya bir API anahtarı). Satır içi ortam değişkeni önekleri bu yapılandırmalar tarafından geçersiz kılınır. Güvenilir yöntem bir `--settings` geçersiz kılma dosyası kullanmaktır.

```powershell
@'
{
  "env": {
    "CLAUDE_CODE_USE_VERTEX": "",
    "ANTHROPIC_VERTEX_PROJECT_ID": "",
    "CLOUD_ML_REGION": "",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "sk-anahtarınız-buraya",
    "ANTHROPIC_API_KEY": "sk-anahtarınız-buraya"
  }
}
'@ | Set-Content -Path "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json"
```

> **Önemli (Windows farkı):** Linux/macOS'ta `$DEEPSEEK_API_KEY` ortam değişkeni kullanılır, ancak Windows'ta bu değişken otomatik yüklenmediği için API anahtarını **doğrudan** `ANTHROPIC_AUTH_TOKEN` ve `ANTHROPIC_API_KEY` alanlarına yazmanız gerekir. `sk-anahtarınız-buraya` kısmını kendi anahtarınızla değiştirin.

İlk 4 anahtardaki boş dizgiler Vertex / Bedrock / OAuth tabanlı varsayılanları etkisiz hale getirir. Alttaki 3 anahtar ise Claude Code'u DeepSeek'in Anthropic uyumlu uç noktasına yönlendirir.

### 4. Claude Code'u DeepSeek ile çalıştırın

```powershell
claude --bare `
  --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" `
  --model sonnet `
  "Bana auth, JWT ve testler içeren bir REST API yap"
```

> **PowerShell satır devamı:** Windows'ta `\` yerine `` ` `` (backtick) kullanılır.

Bu kadar. Claude Code artık **o tek komut için** DeepSeek V4 Flash ile konuşuyor (sonnet yazmasına aldırmayın). Bayraksız düz `claude` komutu normal arka ucunuzu kullanmaya devam eder.

`--bare` bayrağı gereklidir — Claude Code'a kimlik bilgilerini yalnızca ayar dosyasından okumasını söyler; OAuth anahtar zincirini veya diğer otomatik algılanan sağlayıcıları kullanmaz.

### 5. Yönlendirmenin gerçekleştiğini doğrulayın

```powershell
# Geçici log dizinini oluşturun (yoksa)
$logFile = "$env:TEMP\check.log"

claude --bare `
  --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" `
  --debug-file $logFile `
  --model sonnet `
  "Şunu cevapla: SWAP_TEST"

# Log içinden API isteğini bulun
Select-String -Path $logFile -Pattern "API REQUEST" | Select-Object -First 1
```

URL'de `/anthropic/v1/messages` görmelisiniz. Eğer `/v1/projects/.../publishers/anthropic/...` görüyorsanız hala Vertex'e bağlısınız; `bedrock-runtime` görüyorsanız AWS Bedrock üzerindesiniz demektir — JSON dosyasındaki Vertex/proje anahtarlarının boş dizgi içerdiğini kontrol edin.

---

## Her iki arka ucu yan yana çalıştırın

İki PowerShell penceresi, iki arka uç, aynı anda:

```powershell
# Pencere 1 — normal Claude Code'unuz (Vertex / Bedrock / Anthropic API anahtarı — değişmedi)
claude --model opus "Çok bölgeli bir yedekleme sistemi tasarla"

# Pencere 2 — DeepSeek arka ucu
claude --bare `
  --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" `
  --model sonnet `
  "Bu kod tabanını async/await'e yeniden düzenle"
```

Çakışma yok. Farklı ayar kaynakları, farklı arka uçlar, ikisi de aktif.

---

## İsteğe bağlı: Takma ad (function) ile komutu kısaltın

PowerShell'de alias komut argümanlarını desteklemediği için bir **function** tanımlamanız gerekir. PowerShell profilinizi açın:

```powershell
# Profil dosyasını açın (yoksa oluşturulur)
if (!(Test-Path $PROFILE)) { New-Item -Type File -Path $PROFILE -Force }
notepad $PROFILE
```

Profil dosyasına şu satırı ekleyin:

```powershell
function claude-cheap {
    claude --bare --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" --model sonnet @args
}
```

Dosyayı kaydedin ve profili yeniden yükleyin:

```powershell
. $PROFILE
```

Ardından:

- `claude-cheap "Bunu yeniden düzenle"` → DeepSeek V4 Flash
- `claude "Zor problem"` → varsayılan arka ucunuz

İki komut, iki arka uç, yan yana.

---

## Nasıl çalışır?

Claude Code iki yapılandırma anahtarını dikkate alır: `ANTHROPIC_BASE_URL` (API isteğinin nereye gönderileceği) ve `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_API_KEY` (kimlik doğrulama başlığı). DeepSeek, `https://api.deepseek.com/anthropic` adresinde Claude'nun beklediği aynı JSON yapısını konuşan bir Anthropic uyumlu uç nokta sunar.

Bu anahtarları `--settings` aracılığıyla sağlayarak (kullanıcı düzeyindeki ayar dosyasını geçersiz kılar), herhangi bir global yapılandırmaya dokunmadan tek bir `claude` çağrısını DeepSeek'e yönlendirebilirsiniz.

`--bare` bayrağı gereklidir çünkü aksi halde OAuth anahtar zinciri ve otomatik algılanan sağlayıcılar (Vertex AI, AWS Bedrock, Anthropic API anahtarı) ortam ayarlarına karşı öncelik savaşını kazanır.

---

## Notlar ve sorun giderme

**`--model sonnet` veya `--model opus` kullanın.** Claude Code model adlarını bir Anthropic izin listesine göre doğrular. DeepSeek uyumluluk uç noktası bu takma adları sunucu tarafında eşler (varsayılan olarak sonnet → DeepSeek V4 Flash). Doğrudan `--model deepseek-v4-pro` **geçemezsiniz**; Claude Code bunu reddeder.

**Özellikle DeepSeek V4 Pro mu istiyorsunuz?** Pro, düşünce zinciri akıl yürütmesi kullanır ve tipik kodlama görevleri için Flash'tan yaklaşık 5 kat daha yavaştır. Çoğu kodlama için Flash doğru seçimdir. Yine de Pro'ya ihtiyacınız varsa, DeepSeek API'sini curl veya Python ile doğrudan çağırın (Claude Code'un izin listesini atlar).

**Etkileşimli çalışırken `Auth conflict` uyarısı mı alıyorsunuz?** Bu, Claude Code'un hem bir ortam tokeni hem de yönetilen bir giriş gördüğü anlamına gelir. `--bare` bayrağı OAuth/anahtar zincirini yoksayarak bunu çözer — komutunuzda bulunduğundan emin olun.

**Hala Anthropic yanıtları mı alıyorsunuz?** Gerçek API URL'sini `--debug-file` ile kontrol edin:

```powershell
$logFile = "$env:TEMP\check.log"

claude --bare `
  --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" `
  --debug-file $logFile `
  --model sonnet `
  "test"

Select-String -Path $logFile -Pattern "API REQUEST"
```

URL `projects/.../publishers/anthropic` içeriyorsa Vertex'e, `bedrock-runtime` içeriyorsa AWS Bedrock'a bağlısınız demektir. Geçersiz kılma dosyası `/anthropic/v1/messages` üretmelidir — üretmiyorsa, JSON'ın üstündeki boş-dizgi anahtarları görevini yapmıyordur (JSON sözdizimini kontrol edin, PowerShell'i yeniden başlatın, ayar dosyasını yeniden oluşturun).

**PowerShell'e ortam değişkeni olarak `ANTHROPIC_BASE_URL` atamayın.** Diğer arka uçlar yapılandırıldığında ortam değişkenleri öncelik savaşını kazanamaz. Güvenilir şekilde çalışan yöntem `--bare --settings` bayrak kombinasyonudur.

**`Set-Content` kodlama sorunu:** JSON dosyası UTF-8 ile kodlanmalıdır. Karakter bozukluğu görürseniz, `Set-Content` komutuna `-Encoding UTF8` parametresini ekleyin.

---

## Kaynaklar

- DeepSeek API dokümantasyonu: [https://api-docs.deepseek.com](https://api-docs.deepseek.com)
- DeepSeek fiyatlandırma sayfası: [https://api-docs.deepseek.com/models-pricing](https://api-docs.deepseek.com/models-pricing)
- Claude Code dokümantasyonu: [https://docs.anthropic.com/claude/docs/claude-code](https://docs.anthropic.com/claude/docs/claude-code)