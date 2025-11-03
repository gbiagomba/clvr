# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-11-03

### Added
- Comprehensive input validation and sanitization throughout the application
- Path traversal attack prevention with `sanitize_path()` function
- CVSS score and vector validation with proper error messages
- Environment variable support for API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY, OLLAMA_HOST)
- Comprehensive error handling and user-friendly error messages
- Unit test suite with pytest covering core functionality
- Support for extracting JSON from AI responses wrapped in markdown code blocks
- Timeout handling for Ollama API requests (120s default)
- Character encoding support (UTF-8) for international vulnerability reports
- Graceful handling of KeyboardInterrupt with proper exit codes
- Enhanced logging and status messages throughout the application

### Changed
- **BREAKING**: Updated OpenAI provider to use new OpenAI client library (v1.x) instead of deprecated API
- **BREAKING**: API keys now primarily sourced from environment variables instead of command-line arguments for security
- Updated Claude provider to use latest model (claude-3-5-sonnet-20241022)
- Enhanced all AI providers with comprehensive error handling and validation
- Improved CLI help text and descriptions
- Refactored code with proper docstrings and type hints where applicable
- Enhanced Markdown rendering with proper formatting

### Security
- **CRITICAL**: Fixed API key exposure vulnerability - keys no longer visible in process list
- **HIGH**: Added path traversal attack prevention for all file operations
- **MEDIUM**: Added input validation to prevent injection attacks
- **LOW**: Improved error messages to avoid leaking sensitive information
- Added comprehensive CVSS validation to prevent invalid security ratings
- Enhanced schema validation with better error reporting

### Fixed
- Fixed deprecated OpenAI API usage (ChatCompletion.create)
- Fixed missing error handling in AI provider modules
- Fixed potential issues with file path handling on Windows
- Fixed empty seed file handling
- Fixed JSON parsing errors from AI responses
- Fixed missing dependency declarations in requirements.txt

### Documentation
- Added comprehensive inline documentation with docstrings
- Improved CLI help text for all commands
- Enhanced error messages with actionable guidance

## [0.1.0] - 2025-08-28

### Added
- Initial release of clvr
- Interactive vulnerability report creation (`clvr new`)
- JSON schema validation (`clvr validate`)
- AI-powered report generation with multiple providers (OpenAI, Claude, Gemini, Ollama)
- Export to Markdown and JSON formats
- Docker support
- Basic Makefile for common operations

[1.0.0]: https://github.com/yourusername/clvr/releases/tag/v1.0.0
[0.1.0]: https://github.com/yourusername/clvr/releases/tag/v0.1.0
