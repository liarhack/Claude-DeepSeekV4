#!/usr/bin/env bash
#
# Claude DeepSeek V4 Setup Script for Linux/macOS
# Automated installer script
# Author: Tahribat.com / @Liarhack
#
# Usage:
#   ./setup.sh            # Interactive installer
#   ./setup.sh --manual   # Print manual instructions and exit
#   ./setup.sh --help     # Show help

set -uo pipefail
# NOTE: 'set -e' is intentionally NOT used because read()/user cancellation
# must not abort the script abruptly.

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------

DEEPSEEK_BASE_URL="https://api.deepseek.com/anthropic"
CLAUDE_DOCS_URL="https://docs.anthropic.com/claude/docs/claude-code"
DEEPSEEK_PLATFORM_URL="https://platform.deepseek.com"

CONFIG_DIR_NAME="mg-deepseek"
KEY_ENV_FILENAME="key.env"
SETTINGS_FILENAME="claude-deepseek-settings.json"
SCRIPT_VERSION="1.0.0"

# ----------------------------------------------------------------------------
# Colors
# ----------------------------------------------------------------------------

if [[ -t 1 ]]; then
    RED='\033[0;31m'
    GREEN='\033[0;32m'
    YELLOW='\033[1;33m'
    PURPLE='\033[0;35m'
    CYAN='\033[0;36m'
    NC='\033[0m'
    BOLD='\033[1m'
else
    RED='' GREEN='' YELLOW='' PURPLE='' CYAN='' NC='' BOLD=''
fi

# ----------------------------------------------------------------------------
# Output helpers
# ----------------------------------------------------------------------------

print_header() {
    echo -e "\n${PURPLE}${BOLD}============================================================"
    echo "$1"
    echo -e "============================================================${NC}\n"
}

print_success() { echo -e "${GREEN}✓ $1${NC}"; }
print_error()   { echo -e "${RED}✗ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠ $1${NC}"; }
print_info()    { echo -e "${CYAN}ℹ $1${NC}"; }

# ----------------------------------------------------------------------------
# Config helpers
# ----------------------------------------------------------------------------

get_config_dir() {
    echo "$HOME/.config/${CONFIG_DIR_NAME}"
}

# ----------------------------------------------------------------------------
# Input helpers
# ----------------------------------------------------------------------------

ask_yes_no() {
    local prompt="$1"
    local default="${2:-}"
    local hint answer
    if [[ "$default" == "yes" ]]; then
        hint=" [E/h]"
    elif [[ "$default" == "no" ]]; then
        hint=" [e/H]"
    else
        hint=" [e/h]"
    fi
    while true; do
        read -rp "$(echo -e "${BOLD}${prompt}${hint}: ${NC}")" answer || return 1
        answer="${answer,,}"
        if [[ -z "$answer" && -n "$default" ]]; then
            [[ "$default" == "yes" ]] && return 0 || return 1
        fi
        case "$answer" in
            e|evet|y|yes) return 0 ;;
            h|hayir|hayır|n|no) return 1 ;;
            *) print_warning "Lütfen 'e' (evet) veya 'h' (hayır) girin." ;;
        esac
    done
}

ask_choice() {
    local prompt="$1"
    shift
    local valid="$*"
    local choice
    while true; do
        read -rp "$(echo -e "${BOLD}${prompt} ${NC}")" choice || return 1
        if [[ " $valid " == *" $choice "* ]]; then
            echo "$choice"
            return 0
        fi
        print_warning "Geçersiz seçim. Şu seçeneklerden birini girin: $(echo "$valid" | tr ' ' ',')"
    done
}

get_api_key() {
    print_info "DeepSeek API anahtarı gerekiyor"
    echo "1. ${DEEPSEEK_PLATFORM_URL} adresine gidin"
    echo "2. Kaydolun"
    echo "3. Bir API anahtarı oluşturun (sk- ile başlar)"
    echo ""

    while true; do
        # -s: silent (hide input like a password)
        read -rsp "$(echo -e "${BOLD}DeepSeek API anahtarınızı girin (gizli, sk-...): ${NC}")" api_key || return 1
        echo

        if [[ -z "$api_key" ]]; then
            print_warning "Boş anahtar girilemez. Tekrar deneyin."
            continue
        fi

        if [[ "$api_key" =~ ^sk-[A-Za-z0-9]{20,}$ ]]; then
            print_success "API anahtarı geçerli görünüyor"
            echo "$api_key"
            return 0
        else
            print_warning "API anahtarı 'sk-' ile başlamalı ve geçerli karakterler içermelidir. Tekrar deneyin."
        fi
    done
}

# ----------------------------------------------------------------------------
# File operations
# ----------------------------------------------------------------------------

create_directory() {
    local dir="$1"
    if ! mkdir -p "$dir"; then
        print_error "Dizin oluşturulamadı: $dir"
        return 1
    fi
    chmod 700 "$dir" 2>/dev/null || true
    print_success "Dizin oluşturuldu: $dir"
}

create_env_file() {
    local config_dir="$1"
    local api_key="$2"
    local env_file="${config_dir}/${KEY_ENV_FILENAME}"

    printf 'export DEEPSEEK_API_KEY="%s"\n' "$api_key" > "$env_file" || {
        print_error "Ortam değişkeni dosyası oluşturulamadı: $env_file"
        return 1
    }
    chmod 600 "$env_file" 2>/dev/null || true
    print_success "Ortam değişkeni dosyası oluşturuldu: $env_file"
}

create_settings_file() {
    local config_dir="$1"
    local settings_file="${config_dir}/${SETTINGS_FILENAME}"

    cat > "$settings_file" << EOF || {
        print_error "Ayar dosyası oluşturulamadı: $settings_file"
        return 1
    }
{
  "env": {
    "CLAUDE_CODE_USE_VERTEX": "",
    "ANTHROPIC_VERTEX_PROJECT_ID": "",
    "CLOUD_ML_REGION": "",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
    "ANTHROPIC_BASE_URL": "${DEEPSEEK_BASE_URL}",
    "ANTHROPIC_AUTH_TOKEN": "\$DEEPSEEK_API_KEY",
    "ANTHROPIC_API_KEY": "\$DEEPSEEK_API_KEY"
  }
}
EOF

    chmod 600 "$settings_file" 2>/dev/null || true
    print_success "Ayar dosyası oluşturuldu: $settings_file"
}

# ----------------------------------------------------------------------------
# Verification
# ----------------------------------------------------------------------------

verify_installation() {
    local config_dir="$1"
    local all_ok=0

    print_info "Kurulum doğrulanıyor..."

    local env_file="${config_dir}/${KEY_ENV_FILENAME}"
    if [[ -f "$env_file" && -s "$env_file" ]] && grep -q "DEEPSEEK_API_KEY" "$env_file"; then
        print_success "$(basename "$env_file") geçerli"
    else
        print_error "$(basename "$env_file") geçersiz veya eksik"
        all_ok=1
    fi

    local settings_file="${config_dir}/${SETTINGS_FILENAME}"
    if [[ -f "$settings_file" && -s "$settings_file" ]] && grep -q "ANTHROPIC_BASE_URL" "$settings_file"; then
        print_success "$(basename "$settings_file") geçerli"
    else
        print_error "$(basename "$settings_file") geçersiz veya eksik"
        all_ok=1
    fi

    return $all_ok
}

# ----------------------------------------------------------------------------
# Existing setup
# ----------------------------------------------------------------------------

check_existing_setup() {
    local config_dir="$1"
    local found=()
    [[ -f "${config_dir}/${KEY_ENV_FILENAME}" ]] && found+=("$KEY_ENV_FILENAME")
    [[ -f "${config_dir}/${SETTINGS_FILENAME}" ]] && found+=("$SETTINGS_FILENAME")
    printf '%s\n' "${found[@]}"
}

handle_existing_setup() {
    local config_dir="$1"
    shift
    local existing_files=("$@")

    print_warning "Mevcut kurulum tespit edildi:"
    for file in "${existing_files[@]}"; do
        echo "  • $file"
    done
    echo ""
    echo "Seçenekler:"
    echo "  1. Mevcut kurulumu geçersiz kıl ve yeniden oluştur (yedeklenir)"
    echo "  2. Mevcut kurulumu koru ve çık"
    echo "  3. Manuel kurulum talimatlarını göster"

    local choice
    choice=$(ask_choice "Seçiminiz (1-3):" 1 2 3) || return 1

    case "$choice" in
        1)
            print_info "Mevcut kurulum geçersiz kılınıyor (önce yedekleniyor)..."
            for file in "${existing_files[@]}"; do
                local src="${config_dir}/${file}"
                local dst="${config_dir}/${file}.backup"
                if cp "$src" "$dst" 2>/dev/null; then
                    print_success "$file yedeklendi: $dst"
                else
                    print_warning "$file yedeklenemedi"
                fi
            done
            for file in "${existing_files[@]}"; do
                local src="${config_dir}/${file}"
                if rm -f "$src" 2>/dev/null; then
                    print_success "$file silindi"
                else
                    print_warning "$file silinemedi"
                fi
            done
            return 0
            ;;
        2)
            print_info "Mevcut kurulum korunuyor. Çıkılıyor..."
            echo ""
            echo -e "${BOLD}Mevcut kurulum konumu:${NC} $config_dir"
            return 1
            ;;
        3)
            print_manual_instructions
            return 1
            ;;
    esac
}

# ----------------------------------------------------------------------------
# Dependency checks
# ----------------------------------------------------------------------------

check_claude_code() {
    if command -v claude &> /dev/null; then
        local version
        version=$(claude --version 2>/dev/null || echo "bilinmiyor")
        print_success "Claude Code yüklü: $version"
        print_info "DeepSeek entegrasyonunu kurmaya devam edebilirsiniz."
        return 0
    else
        print_warning "Claude Code bulunamadı."
        print_info "Claude Code, bu entegrasyonu kullanmak için gereklidir."
        print_info "Kurulum talimatları için: ${CLAUDE_DOCS_URL}"
        return 1
    fi
}

# ----------------------------------------------------------------------------
# Output: usage + manual
# ----------------------------------------------------------------------------

print_usage_instructions() {
    local config_dir="$1"
    local settings_path="${config_dir}/${SETTINGS_FILENAME}"

    print_header "Kurulum Tamamlandı! 🎉"
    print_success "DeepSeek entegrasyonu başarıyla kuruldu!"
    echo ""

    echo -e "${BOLD}Tek Kullanımlık Komut:${NC}"
    echo -e "${CYAN}claude --bare \\"
    echo "  --settings \"$settings_path\" \\"
    echo "  --model sonnet \\"
    echo "  \"Bana auth, JWT ve testler içeren bir REST API yap\"${NC}"
    echo ""

    echo -e "${BOLD}Doğrulama Komutu:${NC}"
    echo -e "${CYAN}claude --bare --settings \"$settings_path\" \\"
    echo "  --debug-file /tmp/check.log --model sonnet \"Şunu cevapla: SWAP_TEST\"${NC}"
    echo -e "${CYAN}grep \"API REQUEST\" /tmp/check.log | head -1${NC}"
    echo ""

    echo -e "${YELLOW}Önemli:${NC}"
    echo "• Düz 'claude' komutu hala varsayılan arka ucunuzu kullanır"
    echo "• '--bare' bayrağı gereklidir (OAuth/anahtar zincirini devre dışı bırakır)"
    echo "• Model adı 'sonnet' veya 'opus' olmalı (otomatik olarak DeepSeek V4 Flash'a eşlenir)"
}

print_manual_instructions() {
    print_header "Manuel Kurulum Talimatları"
    local config_dir
    config_dir=$(get_config_dir)

    echo -e "${BOLD}1. DeepSeek API Anahtarı Alın:${NC}"
    echo "   ${DEEPSEEK_PLATFORM_URL} adresine gidin ve kaydolun"
    echo ""

    echo -e "${BOLD}2. Dizin Oluşturun:${NC}"
    echo "   mkdir -p $config_dir"
    echo "   chmod 700 $config_dir"
    echo ""

    echo -e "${BOLD}3. API Anahtarını Kaydedin:${NC}"
    echo "   echo 'export DEEPSEEK_API_KEY=\"sk-anahtar-buraya\"' > $config_dir/${KEY_ENV_FILENAME}"
    echo "   chmod 600 $config_dir/${KEY_ENV_FILENAME}"
    echo "   source $config_dir/${KEY_ENV_FILENAME}"
    echo ""

    echo -e "${BOLD}4. Ayar Dosyası Oluşturun:${NC}"
    echo "   cat > $config_dir/${SETTINGS_FILENAME} << 'EOF'"
    cat << 'EOF'
{
  "env": {
    "CLAUDE_CODE_USE_VERTEX": "",
    "ANTHROPIC_VERTEX_PROJECT_ID": "",
    "CLOUD_ML_REGION": "",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "$DEEPSEEK_API_KEY",
    "ANTHROPIC_API_KEY": "$DEEPSEEK_API_KEY"
  }
}
EOF
    echo "   EOF"
    echo "   chmod 600 $config_dir/${SETTINGS_FILENAME}"
}

# ----------------------------------------------------------------------------
# Installation flow
# ----------------------------------------------------------------------------

run_automatic_installation() {
    local config_dir="$1"

    print_header "Otomatik Kurulum Başlıyor"
    print_info "Yapılandırma dizini: $config_dir"

    create_directory "$config_dir" || return 1

    local api_key
    api_key=$(get_api_key) || return 1

    create_env_file "$config_dir" "$api_key" || return 1
    create_settings_file "$config_dir" || return 1

    if ! verify_installation "$config_dir"; then
        print_error "Kurulum doğrulaması başarısız oldu"
        return 1
    fi

    print_usage_instructions "$config_dir"
    return 0
}

# ----------------------------------------------------------------------------
# Help / version
# ----------------------------------------------------------------------------

show_help() {
    cat << EOF
Claude DeepSeek V4 Kurulum Aracı v${SCRIPT_VERSION}

Kullanım:
  ./setup.sh             Etkileşimli kurulumu başlat
  ./setup.sh --manual    Manuel kurulum talimatlarını göster ve çık
  ./setup.sh --help      Bu yardım mesajını göster
  ./setup.sh --version   Sürüm bilgisini göster

Kurulum sonrası kullanım için readme2.md dosyasına bakın.
EOF
}

# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

main() {
    # Parse arguments
    for arg in "$@"; do
        case "$arg" in
            --help|-h)
                show_help
                exit 0
                ;;
            --manual)
                print_manual_instructions
                exit 0
                ;;
            --version)
                echo "v${SCRIPT_VERSION}"
                exit 0
                ;;
            *)
                print_error "Bilinmeyen argüman: $arg"
                show_help
                exit 1
                ;;
        esac
    done

    print_header "Claude DeepSeek V4 Kurulum Aracı"

    echo -e "${BOLD}Sistem:${NC} $(uname -s) $(uname -r)"
    echo -e "${BOLD}Platform:${NC} $(uname -m)"
    echo ""

    # 1. Check Claude Code
    if ! check_claude_code; then
        if ! ask_yes_no "Yine de devam etmek istiyor musunuz?" "no"; then
            print_info "Kurulum iptal edildi."
            exit 0
        fi
        print_info "Devam ediliyor..."
    fi

    # 2. Check existing setup (single definition)
    local config_dir
    config_dir=$(get_config_dir)

    # Read existing files into array safely
    local existing_files=()
    while IFS= read -r line; do
        [[ -n "$line" ]] && existing_files+=("$line")
    done < <(check_existing_setup "$config_dir")

    if [[ ${#existing_files[@]} -gt 0 ]]; then
        if ! handle_existing_setup "$config_dir" "${existing_files[@]}"; then
            exit 0
        fi
    fi

    # 3. Choose method
    echo ""
    echo -e "${BOLD}Kurulum yöntemini seçin:${NC}"
    echo -e "  ${GREEN}1${NC}. Otomatik kurulum (önerilen)"
    echo -e "  ${GREEN}2${NC}. Manuel kurulum talimatlarını göster"
    echo -e "  ${GREEN}3${NC}. Çıkış"
    echo ""

    local choice
    choice=$(ask_choice "Seçiminiz (1-3):" 1 2 3) || exit 0

    case "$choice" in
        1)
            if ! run_automatic_installation "$config_dir"; then
                exit 1
            fi
            ;;
        2)
            print_manual_instructions
            ;;
        3)
            print_info "Çıkılıyor..."
            ;;
    esac
}

main "$@"