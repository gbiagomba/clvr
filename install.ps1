# clvr installation script for Windows
# Requires: PowerShell 5.1+ and Windows 10+

# Ensure script stops on errors
$ErrorActionPreference = "Stop"

# Colors for output
function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Green
}

function Write-Warn {
    param([string]$Message)
    Write-Host "[WARN] $Message" -ForegroundColor Yellow
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Check if command exists
function Test-Command {
    param([string]$Command)
    $null -ne (Get-Command $Command -ErrorAction SilentlyContinue)
}

# Check if running as administrator
function Test-Admin {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Install Python using winget
function Install-Python {
    Write-Info "Checking for Python installation..."

    if (Test-Command python) {
        $version = python --version 2>&1
        Write-Info "Python is already installed: $version"
        return
    }

    Write-Warn "Python not found. Attempting to install via winget..."

    if (Test-Command winget) {
        try {
            winget install Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
            Write-Info "Python installed successfully via winget"

            # Refresh PATH
            $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

            if (-not (Test-Command python)) {
                Write-Warn "Python installed but not in PATH. Please restart your terminal"
                Read-Host "Press Enter to continue after restarting terminal"
            }
        }
        catch {
            Write-Error-Custom "Failed to install Python via winget: $_"
            Write-Info "Please download Python from https://www.python.org/downloads/"
            exit 1
        }
    }
    else {
        Write-Error-Custom "winget not found. Please install Python manually from https://www.python.org/downloads/"
        Write-Info "Make sure to check 'Add Python to PATH' during installation"
        exit 1
    }
}

# Main installation
function Main {
    Write-Info "Starting clvr installation for Windows..."
    Write-Info "PowerShell Version: $($PSVersionTable.PSVersion)"

    # Check for Python
    if (-not (Test-Command python)) {
        $response = Read-Host "Python not found. Would you like to install it? (y/n)"
        if ($response -eq 'y' -or $response -eq 'Y') {
            Install-Python
        }
        else {
            Write-Error-Custom "Python 3.8+ is required. Please install it manually"
            exit 1
        }
    }
    else {
        $pythonVersion = python --version 2>&1
        Write-Info "Python found: $pythonVersion"
    }

    # Check Python version (require 3.8+)
    $versionString = python -c "import sys; print('.'.join(map(str, sys.version_info[:2])))"
    $version = [version]$versionString
    if ($version -lt [version]"3.8") {
        Write-Error-Custom "Python 3.8 or higher is required (found $versionString)"
        exit 1
    }

    # Check for pip
    if (-not (Test-Command pip)) {
        Write-Info "Installing pip..."
        python -m ensurepip --upgrade
    }

    # Create virtual environment
    Write-Info "Creating virtual environment..."
    if (-not (Test-Path "venv")) {
        python -m venv venv
        Write-Info "Virtual environment created"
    }
    else {
        Write-Info "Virtual environment already exists"
    }

    # Activate virtual environment
    Write-Info "Activating virtual environment..."
    & ".\venv\Scripts\Activate.ps1"

    # Upgrade pip
    Write-Info "Upgrading pip..."
    python -m pip install --upgrade pip

    # Install dependencies
    Write-Info "Installing dependencies..."
    pip install -r requirements.txt

    # Make CLI executable (set execution policy for Python script)
    Write-Info "Configuring CLI..."

    # Create a wrapper batch file for easier execution
    $wrapperContent = @"
@echo off
"%~dp0venv\Scripts\python.exe" "%~dp0cli\clvr.py" %*
"@
    Set-Content -Path "clvr.bat" -Value $wrapperContent
    Write-Info "Created clvr.bat wrapper"

    # Optionally add to PATH
    if (Test-Admin) {
        $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
        $clvrPath = (Get-Location).Path

        if ($currentPath -notlike "*$clvrPath*") {
            $response = Read-Host "Would you like to add clvr to your PATH? (y/n)"
            if ($response -eq 'y' -or $response -eq 'Y') {
                [Environment]::SetEnvironmentVariable(
                    "Path",
                    "$currentPath;$clvrPath",
                    "User"
                )
                Write-Info "Added to PATH. Restart your terminal for changes to take effect"
            }
        }
    }
    else {
        Write-Warn "Run as Administrator to add clvr to PATH automatically"
    }

    # Run tests
    Write-Info "Running tests..."
    try {
        python -m pytest tests\ -v
        Write-Info "All tests passed!"
    }
    catch {
        Write-Warn "Some tests failed. The installation may still work, but please review the errors"
    }

    Write-Host ""
    Write-Info "Installation complete!"
    Write-Host ""
    Write-Host "To get started:"
    Write-Host "  1. Activate the virtual environment: .\venv\Scripts\Activate.ps1"
    Write-Host "  2. Run clvr: python cli\clvr.py --help"
    Write-Host "  3. Or use the wrapper: .\clvr.bat --help"
    Write-Host ""
    Write-Host "To set up API keys (optional):"
    Write-Host '  $env:OPENAI_API_KEY="your-key-here"'
    Write-Host '  $env:ANTHROPIC_API_KEY="your-key-here"'
    Write-Host '  $env:GOOGLE_API_KEY="your-key-here"'
    Write-Host ""
    Write-Host "To make these permanent, use:"
    Write-Host '  [Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "your-key", "User")'
    Write-Host ""
}

# Run main function
try {
    Main
}
catch {
    Write-Error-Custom "Installation failed: $_"
    exit 1
}
