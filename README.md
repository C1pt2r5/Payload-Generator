# Payload Generator Tool

A GUI-based payload generator tool for security testing and penetration testing. This tool provides categorized attack payloads across different vulnerability types with a clean, user-friendly interface.

## ⚠️ Security Warning

**IMPORTANT: This tool is intended for authorized security testing and educational purposes only.**

- Only use this tool on systems you own or have explicit permission to test
- Unauthorized use of these payloads may be illegal and unethical
- The authors are not responsible for any misuse of this tool
- Always follow responsible disclosure practices
- Ensure you have proper authorization before conducting any security tests

## Features

### Payload Categories

- **SQL Injection**: Union-based, boolean-based, time-based, and error-based injection payloads
- **XSS (Cross-Site Scripting)**: Reflected, stored, and DOM-based XSS payloads
- **404 Bypass**: Directory traversal and path manipulation techniques
- **Access Bypass**: Authentication and authorization bypass techniques
- **Broken Access Control**: Privilege escalation and unauthorized access scenarios
- **OWASP Top 10**: Comprehensive payloads covering current OWASP Top 10 vulnerabilities

### Customization Options

- **Intensity Levels**: Basic, Medium, Advanced complexity levels
- **Custom Parameters**: Add custom parameter names for dynamic payload generation
- **Custom Paths**: Specify custom paths or URLs for path-based payloads
- **Easy Copy**: One-click copy functionality for each generated payload

### Performance Features

- **Fast Generation**: Sub-2-second payload generation for any category
- **Caching**: Intelligent caching system for improved performance
- **Responsive UI**: Optimized interface with smooth interactions
- **Batch Processing**: Efficient handling of large payload sets

## Installation

### Prerequisites

- Python 3.7 or higher
- tkinter (usually included with Python)

### Setup

1. Clone or download this repository
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
python main.py
```

## Usage

### Basic Usage

1. Launch the application using `python main.py`
2. Select a payload category by clicking one of the category buttons
3. Choose your desired intensity level (Basic/Medium/Advanced)
4. Optionally, add custom parameters or paths
5. Generated payloads will appear in the results area
6. Click "Copy Payload X" buttons to copy individual payloads to clipboard

### Intensity Levels

#### Basic

- Simple, fundamental payloads
- Shorter payload length (≤100 characters)
- Essential techniques only
- Good for initial testing

#### Medium (Default)

- Moderately complex payloads
- Balanced complexity and coverage
- Most common evasion techniques
- Recommended for general testing

#### Advanced

- Sophisticated payloads with advanced evasion techniques
- Complex encoding and obfuscation
- Comprehensive technique coverage
- For thorough security assessments

### Custom Parameters

#### Parameter Names

- Enter comma-separated parameter names (e.g., `id,user,search`)
- These will be incorporated into generated payloads where applicable
- Useful for targeting specific application parameters

#### Custom Paths

- Enter comma-separated paths (e.g., `/admin,/api,/login`)
- Used in path-based payloads and directory traversal
- Helpful for testing specific application endpoints

## Application Structure

```
payload-generator/
├── src/
│   ├── generators/          # Payload generators for each category
│   ├── templates/           # Payload templates and patterns
│   ├── ui/                  # User interface components
│   ├── app.py              # Main application controller
│   ├── models.py           # Data models and enums
│   ├── payload_engine.py   # Core payload generation engine
│   └── logging_config.py   # Logging configuration
├── logs/                   # Application logs
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Logging

The application maintains detailed logs in the `logs/` directory:

- **payload_generator.log**: Main application log with rotation
- Logs include payload generation statistics, errors, and user actions
- Log files are automatically rotated when they exceed 10MB
- Up to 5 backup log files are maintained

## Performance

The application is optimized for performance:

- **Payload Generation**: < 2 seconds for any category
- **UI Updates**: < 500ms for button clicks and display updates
- **Application Startup**: < 3 seconds to ready state
- **Memory Usage**: < 50MB base application usage
- **Caching**: Intelligent caching reduces repeated generation time

## Troubleshooting

### Common Issues

#### Application Won't Start

- Ensure Python 3.7+ is installed
- Check that tkinter is available: `python -c "import tkinter"`
- Install missing dependencies: `pip install -r requirements.txt`

#### Slow Performance

- Check available system memory
- Clear application cache if needed
- Reduce payload complexity by using Basic intensity

#### Copy Function Not Working

- The application provides a fallback manual copy window if clipboard access fails
- Ensure no other applications are blocking clipboard access

#### Missing Payloads

- Check logs for template loading errors
- Verify all files in the `src/templates/` directory are present
- Restart the application to reload templates

### Error Reporting

If you encounter issues:

1. Check the log files in the `logs/` directory
2. Note the exact error message and steps to reproduce
3. Include your Python version and operating system information

## Development

### Adding New Payload Categories

1. Create a new generator class in `src/generators/`
2. Create corresponding templates in `src/templates/`
3. Register the generator in `src/payload_engine.py`
4. Add the category to the UI in `src/ui/ui_manager.py`

### Extending Existing Categories

1. Add new templates to the appropriate template file
2. Update the corresponding generator class
3. Test with different intensity levels

## License

This tool is provided for educational and authorized security testing purposes. Users are responsible for ensuring compliance with applicable laws and regulations.

## Contributing

Contributions are welcome! Please ensure:

- All new payloads are for legitimate security testing
- Code follows the existing architecture patterns
- Proper error handling and logging is implemented
- Documentation is updated for new features

## Changelog

### Version 1.0.0

- Initial release with 6 payload categories
- GUI interface with customization options
- Performance optimizations and caching
- Comprehensive logging and error handling
- Cross-platform compatibility (Windows, macOS, Linux)
