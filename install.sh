#!/usr/bin/env bash
# clvr installation script for Unix/Linux/macOS
# Supports: Ubuntu/Debian, CentOS/RHEL/Fedora, Arch, macOS

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Detect OS and package manager
detect_os() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ -f /etc/os-release ]]; then
        . /etc/os-release
        echo "$ID"
    else
        echo "unknown"
    fi
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install Python 3 based on OS
install_python() {
    local os=$(detect_os)

    if command_exists python3; then
        log_info "Python 3 is already installed ($(python3 --version))"
        return 0
    fi

    log_info "Installing Python 3..."

    case "$os" in
        macos)
            if command_exists brew; then
                brew install python3
            else
                log_error "Homebrew not found. Please install Homebrew first: https://brew.sh"
                exit 1
            fi
            ;;
        ubuntu|debian)
            sudo apt-get update
            sudo apt-get install -y python3 python3-pip python3-venv
            ;;
        centos|rhel|fedora)
            if command_exists dnf; then
                sudo dnf install -y python3 python3-pip
            else
                sudo yum install -y python3 python3-pip
            fi
            ;;
        arch|manjaro)
            sudo pacman -Sy --noconfirm python python-pip
            ;;
        *)
            log_error "Unsupported OS: $os"
            log_error "Please install Python 3 manually and re-run this script"
            exit 1
            ;;
    esac

    if command_exists python3; then
        log_info "Python 3 installed successfully"
    else
        log_error "Failed to install Python 3"
        exit 1
    fi
}

# Install pip if not available
install_pip() {
    if command_exists pip3 || python3 -m pip --version >/dev/null 2>&1; then
        log_info "pip is already installed"
        return 0
    fi

    log_info "Installing pip..."

    if command_exists curl; then
        curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
        python3 get-pip.py
        rm get-pip.py
    else
        log_error "curl not found. Please install curl and re-run this script"
        exit 1
    fi
}

# Main installation
main() {
    log_info "Starting clvr installation..."
    log_info "Detected OS: $(detect_os)"

    # Check for Python 3
    if ! command_exists python3; then
        log_warn "Python 3 not found"
        read -p "Would you like to install Python 3? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            install_python
        else
            log_error "Python 3 is required. Please install it manually"
            exit 1
        fi
    else
        log_info "Python 3 found: $(python3 --version)"
    fi

    # Check Python version (require 3.8+)
    python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    if (( $(echo "$python_version < 3.8" | bc -l) )); then
        log_error "Python 3.8 or higher is required (found $python_version)"
        exit 1
    fi

    # Install pip if needed
    install_pip

    # Create virtual environment
    log_info "Creating virtual environment..."
    if [[ ! -d "venv" ]]; then
        python3 -m venv venv
        log_info "Virtual environment created"
    else
        log_info "Virtual environment already exists"
    fi

    # Activate virtual environment
    log_info "Activating virtual environment..."
    # shellcheck disable=SC1091
    source venv/bin/activate

    # Upgrade pip
    log_info "Upgrading pip..."
    python3 -m pip install --upgrade pip

    # Install dependencies
    log_info "Installing dependencies..."
    pip install -r requirements.txt

    # Make CLI executable
    log_info "Making CLI executable..."
    chmod +x cli/clvr.py

    # Create symlink for easier access (optional)
    if [[ -w /usr/local/bin ]]; then
        log_info "Creating symlink in /usr/local/bin..."
        ln -sf "$(pwd)/cli/clvr.py" /usr/local/bin/clvr
        log_info "You can now run 'clvr' from anywhere"
    else
        log_warn "Cannot create symlink in /usr/local/bin (requires sudo)"
        log_info "To install globally, run: sudo ln -sf $(pwd)/cli/clvr.py /usr/local/bin/clvr"
    fi

    # Run tests
    log_info "Running tests..."
    if python3 -m pytest tests/ -v; then
        log_info "All tests passed!"
    else
        log_warn "Some tests failed. The installation may still work, but please review the errors"
    fi

    echo
    log_info "Installation complete!"
    echo
    echo "To get started:"
    echo "  1. Activate the virtual environment: source venv/bin/activate"
    echo "  2. Run clvr: ./cli/clvr.py --help"
    echo
    echo "To set up API keys (optional):"
    echo "  export OPENAI_API_KEY='your-key-here'"
    echo "  export ANTHROPIC_API_KEY='your-key-here'"
    echo "  export GOOGLE_API_KEY='your-key-here'"
    echo
}

# Run main function
main "$@"
