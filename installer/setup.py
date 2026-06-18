#!/usr/bin/env python3
"""
Claude DeepSeek V4 Setup Script
Platform-independent installer for Windows, Linux, and macOS.

Author: Tahribat.com / @Liarhack

Usage:
    python setup.py            # Interactive installer
    python setup.py --help     # Show help
    python setup.py --version  # Show version
"""

import argparse
import getpass
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

__version__ = "1.0.0"

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------

DEEPSEEK_BASE_URL = "https://api.deepseek.com/anthropic"
CLAUDE_DOCS_URL = "https://docs.anthropic.com/claude/docs/claude-code"
DEEPSEEK_PLATFORM_URL = "https://platform.deepseek.com"

CONFIG_DIR_NAME = "mg-deepseek"
KEY_ENV_FILENAME = "key.env"
SETTINGS_FILENAME = "claude-deepseek-settings.json"

API_KEY_PATTERN = re.compile(r"^sk-[A-Za-z0-9]{20,}$")


# ----------------------------------------------------------------------------
# Terminal output helpers
# ----------------------------------------------------------------------------

class _Colors:
    """ANSI color codes (disabled on Windows legacy consoles)."""
    HEADER = '\033[95m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

    @classmethod
    def enabled(cls):
        """Enable ANSI colors only on capable terminals."""
        if sys.platform == 'win32':
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                return bool(kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7))
            except Exception:
                return False
        return sys.stdout.isatty()


def _c(color, text):
    """Wrap text with color codes if colors are enabled."""
    if _Colors.enabled():
        return f"{color}{text}{_Colors.ENDC}"
    return text


def print_header(text):
    width = 60
    print()
    print(_c(_Colors.HEADER + _Colors.BOLD, '=' * width))
    print(_c(_Colors.HEADER + _Colors.BOLD, text.center(width)))
    print(_c(_Colors.HEADER + _Colors.BOLD, '=' * width))
    print()


def print_success(text):
    print(_c(_Colors.OKGREEN, f"✓ {text}"))


def print_error(text):
    print(_c(_Colors.FAIL, f"✗ {text}"))


def print_warning(text):
    print(_c(_Colors.WARNING, f"⚠ {text}"))


def print_info(text):
    print(_c(_Colors.OKCYAN, f"ℹ {text}"))


# ----------------------------------------------------------------------------
# Platform helpers
# ----------------------------------------------------------------------------

def is_windows():
    return platform.system().lower() == 'windows'


def get_config_dir():
    """Get platform-specific config directory."""
    return Path.home() / '.config' / CONFIG_DIR_NAME


def get_temp_dir():
    """Get platform-appropriate temp directory."""
    if is_windows():
        return Path(os.environ.get('TEMP', Path.home() / 'AppData' / 'Local' / 'Temp'))
    return Path('/tmp')


def set_secure_permissions(path, dir_mode=False):
    """Set owner-only permissions. On Windows this is effectively a no-op
    since chmod does not map to NTFS ACLs."""
    if is_windows():
        return
    try:
        os.chmod(path, 0o700 if dir_mode else 0o600)
    except OSError:
        pass


# ----------------------------------------------------------------------------
# Input helpers
# ----------------------------------------------------------------------------

def ask_yes_no(prompt, default=None):
    """Ask a yes/no question with validation."""
    hint = " [e/h]" if default is None else (f" [E/h]" if default else f" [e/H]")
    yes_words = {'e', 'evet', 'y', 'yes'}
    no_words = {'h', 'hayir', 'hayır', 'n', 'no', 'nor'}
    while True:
        try:
            answer = input(f"{_c(_Colors.BOLD, prompt)}{hint}: ").strip().lower()
        except EOFError:
            if default is not None:
                return default
            print_warning("Lütfen 'e' veya 'h' girin.")
            continue
        if not answer and default is not None:
            return default
        if answer in yes_words:
            return True
        if answer in no_words:
            return False
        print_warning("Lütfen 'e' (evet) veya 'h' (hayır) girin.")


def ask_choice(prompt, options, default=None):
    """Ask user to choose a numeric option."""
    while True:
        try:
            answer = input(f"{_c(_Colors.BOLD, prompt)} ").strip()
        except EOFError:
            if default is not None:
                return default
            continue
        if not answer and default is not None:
            return default
        if answer in options:
            return answer
        print_warning(f"Geçersiz seçim. Lütfen şu seçeneklerden birini girin: {', '.join(options)}")


def get_api_key():
    """Get DeepSeek API key from user input (hidden, validated)."""
    print_info("DeepSeek API anahtarı gerekiyor")
    print(f"1. {DEEPSEEK_PLATFORM_URL} adresine gidin")
    print("2. Kaydolun")
    print("3. Bir API anahtarı oluşturun (sk- ile başlar)\n")

    while True:
        try:
            api_key = getpass.getpass(
                _c(_Colors.BOLD, "DeepSeek API anahtarınızı girin (gizli, sk-...): ")
            ).strip()
        except EOFError:
            print_warning("Giriş alınamadı, tekrar deneyin.")
            continue

        if not api_key:
            print_warning("Boş anahtar girilemez. Tekrar deneyin.")
            continue

        if not API_KEY_PATTERN.match(api_key):
            print_warning(
                "API anahtarı 'sk-' ile başlamalı ve geçerli karakterler içermelidir. "
                "Tekrar deneyin."
            )
            continue

        print_success("API anahtarı geçerli görünüyor")
        return api_key


# ----------------------------------------------------------------------------
# File operations
# ----------------------------------------------------------------------------

def create_directory(path):
    """Create directory with secure permissions."""
    try:
        path.mkdir(parents=True, exist_ok=True)
        set_secure_permissions(path, dir_mode=True)
        return True
    except OSError as e:
        print_error(f"Dizin oluşturulamadı: {e}")
        return False


def build_env_content(api_key):
    """Build environment file content (Unix-style export)."""
    return f'export DEEPSEEK_API_KEY="{api_key}"\n'


def build_settings_dict():
    """Build the Claude Code settings override dict."""
    return {
        "env": {
            "CLAUDE_CODE_USE_VERTEX": "",
            "ANTHROPIC_VERTEX_PROJECT_ID": "",
            "CLOUD_ML_REGION": "",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
            "ANTHROPIC_BASE_URL": DEEPSEEK_BASE_URL,
            "ANTHROPIC_AUTH_TOKEN": "$DEEPSEEK_API_KEY",
            "ANTHROPIC_API_KEY": "$DEEPSEEK_API_KEY",
        }
    }


def write_text_secure(path, content):
    """Write text to file and set secure permissions."""
    try:
        path.write_text(content, encoding='utf-8')
        set_secure_permissions(path, dir_mode=False)
        return True
    except OSError as e:
        print_error(f"Dosya yazılamadı ({path}): {e}")
        return False


def create_env_file(config_dir, api_key):
    """Create the environment file containing the API key."""
    env_file = config_dir / KEY_ENV_FILENAME
    if write_text_secure(env_file, build_env_content(api_key)):
        print_success(f"Ortam değişkeni dosyası oluşturuldu: {env_file}")
        return True
    return False


def create_settings_file(config_dir):
    """Create the Claude Code settings override file."""
    settings_file = config_dir / SETTINGS_FILENAME
    content = json.dumps(build_settings_dict(), indent=2, ensure_ascii=False) + "\n"
    if write_text_secure(settings_file, content):
        print_success(f"Ayar dosyası oluşturuldu: {settings_file}")
        return True
    return False


# ----------------------------------------------------------------------------
# Verification
# ----------------------------------------------------------------------------

def verify_installation(config_dir):
    """Verify that all required files exist and are non-empty."""
    print_info("Kurulum doğrulanıyor...")
    checks = [
        (config_dir / KEY_ENV_FILENAME, "DEEPSEEK_API_KEY"),
        (config_dir / SETTINGS_FILENAME, '"ANTHROPIC_BASE_URL"'),
    ]
    all_ok = True
    for path, needle in checks:
        if not path.exists():
            print_error(f"{path.name} bulunamadı")
            all_ok = False
            continue
        try:
            content = path.read_text(encoding='utf-8')
        except OSError:
            print_error(f"{path.name} okunamadı")
            all_ok = False
            continue
        if needle not in content:
            print_error(f"{path.name} beklenen içeriği içermiyor ({needle!r} eksik)")
            all_ok = False
            continue
        print_success(f"{path.name} geçerli")
    return all_ok


# ----------------------------------------------------------------------------
# Existing setup handling
# ----------------------------------------------------------------------------

def check_existing_setup(config_dir):
    """Return list of existing setup filenames."""
    found = []
    for name in (KEY_ENV_FILENAME, SETTINGS_FILENAME):
        if (config_dir / name).exists():
            found.append(name)
    return found


def backup_file(config_dir, filename):
    """Backup a file with .backup suffix, returning the backup path."""
    src = config_dir / filename
    dst = config_dir / f"{filename}.backup"
    try:
        shutil.copy2(src, dst)
        print_success(f"{filename} yedeklendi: {dst}")
        return True
    except OSError as e:
        print_warning(f"{filename} yedeklenemedi: {e}")
        return False


def remove_file(config_dir, filename):
    """Remove a file from config dir."""
    src = config_dir / filename
    try:
        src.unlink()
        print_success(f"{filename} silindi")
        return True
    except OSError as e:
        print_warning(f"{filename} silinemedi: {e}")
        return False


def handle_existing_setup(config_dir, existing_files):
    """Handle existing installation. Returns True to proceed, False to abort."""
    print_warning("Mevcut kurulum tespit edildi:")
    for filename in existing_files:
        print(f"  • {filename}")
    print("\nSeçenekler:")
    print("  1. Mevcut kurulumu geçersiz kıl ve yeniden oluştur (yedeklenir)")
    print("  2. Mevcut kurulumu koru ve çık")
    print("  3. Manuel kurulum talimatlarını göster")

    choice = ask_choice("\nSeçiminiz (1-3):", {'1', '2', '3'})

    if choice == '1':
        print_info("Mevcut kurulum geçersiz kılınıyor (önce yedekleniyor)...")
        for filename in existing_files:
            backup_file(config_dir, filename)
        for filename in existing_files:
            remove_file(config_dir, filename)
        return True
    if choice == '2':
        print_info("Mevcut kurulum korunuyor. Çıkılıyor...")
        print(f"\n{_c(_Colors.BOLD, 'Mevcut kurulum konumu:')} {config_dir}")
        return False
    # choice == '3'
    print_manual_installation_instructions()
    return False


# ----------------------------------------------------------------------------
# Dependency checks
# ----------------------------------------------------------------------------

def check_claude_code_installed():
    """Check if Claude Code is installed; returns (bool, version_or_None)."""
    try:
        result = subprocess.run(
            ['claude', '--version'],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return True, result.stdout.strip() or "bilinmiyor"
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        pass
    return False, None


# ----------------------------------------------------------------------------
# Output: usage + manual instructions
# ----------------------------------------------------------------------------

def print_usage_instructions(config_dir):
    """Print post-install usage instructions tailored to the platform."""
    settings_path = config_dir / SETTINGS_FILENAME
    temp_log = get_temp_dir() / "check.log"
    line_cont = "`" if is_windows() else "\\"

    print_header("Kurulum Tamamlandı! 🎉")
    print_success("DeepSeek entegrasyonu başarıyla kuruldu!\n")

    print(_c(_Colors.BOLD, "Tek Kullanımlık Komut:"))
    print(_c(_Colors.OKCYAN,
        f"claude --bare {line_cont}\n"
        f"  --settings \"{settings_path}\" {line_cont}\n"
        f"  --model sonnet {line_cont}\n"
        f"  \"Bana auth, JWT ve testler içeren bir REST API yap\""
    ))
    print()

    print(_c(_Colors.BOLD, "Doğrulama Komutu:"))
    print(_c(_Colors.OKCYAN,
        f"claude --bare --settings \"{settings_path}\" {line_cont}\n"
        f"  --debug-file \"{temp_log}\" --model sonnet \"Şunu cevapla: SWAP_TEST\""
    ))
    if is_windows():
        print(_c(_Colors.OKCYAN, f'Select-String "API REQUEST" "{temp_log}" | Select-Object -First 1'))
    else:
        print(_c(_Colors.OKCYAN, f'grep "API REQUEST" "{temp_log}" | head -1'))
    print()

    print(_c(_Colors.WARNING, "Önemli:"))
    print("• Düz `claude` komutu hala varsayılan arka ucunuzu kullanır")
    print("• `--bare` bayrağı gereklidir (OAuth/anahtar zincirini devre dışı bırakır)")
    print("• Model adı `sonnet` veya `opus` olmalı (otomatik olarak DeepSeek V4 Flash'a eşlenir)")


def print_manual_installation_instructions():
    """Print step-by-step manual installation instructions."""
    print_header("Manuel Kurulum Talimatları")
    config_dir = get_config_dir()

    print(_c(_Colors.BOLD, "1. DeepSeek API Anahtarı Alın:"))
    print(f"   {DEEPSEEK_PLATFORM_URL} adresine gidin ve kaydolun\n")

    print(_c(_Colors.BOLD, "2. Dizin Oluşturun:"))
    if is_windows():
        print(f'   New-Item -ItemType Directory -Force -Path "{config_dir}"\n')
    else:
        print(f"   mkdir -p {config_dir}")
        print(f"   chmod 700 {config_dir}\n")

    print(_c(_Colors.BOLD, "3. API Anahtarını Kaydedin:"))
    if is_windows():
        print(f'   Set-Content -Path "{config_dir}\\{KEY_ENV_FILENAME}" `')
        print(f'     -Value \'export DEEPSEEK_API_KEY="sk-anahtar-buraya"\'\n')
    else:
        print(f"   echo 'export DEEPSEEK_API_KEY=\"sk-anahtar-buraya\"' > {config_dir}/{KEY_ENV_FILENAME}")
        print(f"   chmod 600 {config_dir}/{KEY_ENV_FILENAME}")
        print(f"   source {config_dir}/{KEY_ENV_FILENAME}\n")

    print(_c(_Colors.BOLD, "4. Ayar Dosyası Oluşturun:"))
    print(f"   Konum: {config_dir / SETTINGS_FILENAME}")
    print("   İçerik:\n")
    settings = build_settings_dict()
    print(_c(_Colors.OKCYAN, json.dumps(settings, indent=2, ensure_ascii=False)))
    print()

    if not is_windows():
        print(_c(_Colors.BOLD, "5. İzinleri Ayarlayın:"))
        print(f"   chmod 600 {config_dir}/{SETTINGS_FILENAME}")


# ----------------------------------------------------------------------------
# Installation flow
# ----------------------------------------------------------------------------

def run_automatic_installation(config_dir):
    """Run the full automatic installation flow."""
    print_header("Otomatik Kurulum Başlıyor")
    print_info(f"Yapılandırma dizini: {config_dir}")

    if not create_directory(config_dir):
        return False

    api_key = get_api_key()

    if not create_env_file(config_dir, api_key):
        return False

    if not create_settings_file(config_dir):
        return False

    if not verify_installation(config_dir):
        print_error("Kurulum doğrulaması başarısız oldu")
        return False

    print_usage_instructions(config_dir)
    return True


def main(argv=None):
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Claude DeepSeek V4 Kurulum Aracı",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Kurulum sonrası kullanım için readme2.md dosyasına bakın.\n"
            "Manuel kurulum talimatları için: python setup.py --manual"
        ),
    )
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    parser.add_argument('--manual', action='store_true', help='Manuel kurulum talimatlarını göster ve çık')
    args = parser.parse_args(argv)

    if args.manual:
        print_manual_installation_instructions()
        return 0

    print_header("Claude DeepSeek V4 Kurulum Aracı")
    print(f"{_c(_Colors.BOLD, 'Sistem:')} {platform.system()} {platform.release()}")
    print(f"{_c(_Colors.BOLD, 'Platform:')} {platform.machine()}")
    print(f"{_c(_Colors.BOLD, 'Python:')} {sys.version.split()[0]}")

    # 1. Check Claude Code
    claude_installed, claude_version = check_claude_code_installed()
    if claude_installed:
        print_success(f"Claude Code yüklü: {claude_version}")
        print_info("DeepSeek entegrasyonunu kurmaya devam edebilirsiniz.\n")
    else:
        print_warning("Claude Code bulunamadı.")
        print_info("Claude Code, bu entegrasyonu kullanmak için gereklidir.")
        print(f"Kurulum talimatları için: {CLAUDE_DOCS_URL}")
        if not ask_yes_no("\nYine de devam etmek istiyor musunuz?", default=False):
            print_info("Kurulum iptal edildi.")
            return 0
        print_info("Devam ediliyor...\n")

    # 2. Check existing setup
    config_dir = get_config_dir()
    existing_files = check_existing_setup(config_dir)
    if existing_files:
        if not handle_existing_setup(config_dir, existing_files):
            return 0

    # 3. Choose method
    print(f"\n{_c(_Colors.BOLD, 'Kurulum yöntemini seçin:')}")
    print(f"  {_c(_Colors.OKGREEN, '1')}. Otomatik kurulum (önerilen)")
    print(f"  {_c(_Colors.OKGREEN, '2')}. Manuel kurulum talimatlarını göster")
    print(f"  {_c(_Colors.OKGREEN, '3')}. Çıkış")

    choice = ask_choice("\nSeçiminiz (1-3):", {'1', '2', '3'})

    if choice == '1':
        if run_automatic_installation(config_dir):
            return 0
        return 1
    if choice == '2':
        print_manual_installation_instructions()
        return 0
    # choice == '3'
    print_info("Çıkılıyor...")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n{_c(_Colors.WARNING, 'Kurulum kullanıcı tarafından iptal edildi')}")
        sys.exit(130)
    except Exception as e:
        print_error(f"Beklenmeyen bir hata oluştu: {e}")
        sys.exit(1)