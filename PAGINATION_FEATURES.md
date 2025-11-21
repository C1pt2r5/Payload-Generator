# Payload Generator - Pagination and URL Features

## New Features Implemented

### 1. URL Input Field

- **Location**: Prominently displayed at the top of the GUI
- **Features**:
  - Clear input field for target website URL
  - Real-time URL validation with visual indicators (✓ Valid URL / ⚠ Invalid URL)
  - Placeholder text: "<https://example.com>"
  - Auto-clear placeholder on focus
  - Security validation to prevent dangerous URLs
  - Help text explaining the feature

### 2. URL-Targeted Payloads

- **XSS Payloads**: Added URL-specific XSS payloads that incorporate the target URL
  - Basic: Simple redirects and data exfiltration
  - Medium: Conditional redirects and advanced targeting
  - Advanced: Obfuscated and sophisticated URL-based attacks
  
- **SQL Injection Payloads**: Added URL-targeted SQL injection payloads
  - Basic: Simple URL insertions and redirects
  - Medium: URL-based data exfiltration
  - Advanced: Complex URL-based SQL attacks

### 3. Unlimited Payload Generation with Pagination

- **No Limits**: Removed artificial payload generation limits
- **Pagination Controls**:
  - Previous/Next buttons for navigation
  - Page indicator showing current page and total pages
  - Payload counter showing range (e.g., "Showing 1-20 of 150 payloads")
  - Configurable payloads per page (10, 20, 50, 100)

### 4. Enhanced User Experience

- **Keyboard Shortcuts**:
  - `Ctrl+Left`: Previous page
  - `Ctrl+Right`: Next page
  - `Home`: Go to first page
  - `End`: Go to last page

- **Performance Optimizations**:
  - Efficient pagination rendering
  - Batch processing for large payload sets
  - Responsive UI updates

## How It Works

### URL Integration

1. User enters target URL in the top input field
2. URL is validated for format and security
3. When generating payloads, the URL is automatically incorporated:
   - `{url}` placeholder is replaced with the full URL
   - `{domain}` placeholder is replaced with the domain
   - `{scheme}` placeholder is replaced with http/https
   - `{path}` placeholder is replaced with the URL path

### Pagination System

1. All payloads are generated without limits
2. Payloads are stored in memory for fast pagination
3. Only the current page is displayed in the UI
4. Navigation updates the display without regenerating payloads
5. Copy buttons are numbered according to the global payload index

## Example Usage

### URL-Targeted XSS

Input URL: `https://target-site.com`
Generated payload: `<script>window.location='https://target-site.com/xss-test'</script>`

### URL-Targeted SQL Injection

Input URL: `https://target-site.com`
Generated payload: `' UNION SELECT 1,'https://target-site.com/exfil?data=',@@version--`

### Pagination Navigation

- Generate 500 XSS payloads
- View payloads 1-20 on page 1
- Click "Next" to view payloads 21-40 on page 2
- Change "Per page" to 50 to view payloads 1-50 on page 1
- Use Ctrl+Right to quickly navigate to next page

## Technical Implementation

### Files Modified

- `src/ui/ui_manager.py`: Added URL input section and pagination controls
- `src/templates/xss_templates.py`: Added URL_TARGETED payload categories
- `src/templates/sql_templates.py`: Added URL_TARGETED payload categories
- `src/generators/xss.py`: Added url_targeted technique
- `src/generators/sql_injection.py`: Added url_targeted technique
- `src/generators/base_generator.py`: Enhanced URL parameter substitution

### Key Classes and Methods

- `UIManager._create_url_input_section()`: Creates URL input interface
- `UIManager._update_pagination_info()`: Manages pagination state
- `UIManager._display_current_page()`: Renders current page payloads
- `BasePayloadGenerator.apply_custom_parameters()`: Enhanced URL substitution

## Security Considerations

- URL validation prevents dangerous schemes (javascript:, data:, file:)
- Local addresses (localhost, 127.0.0.1) are blocked
- URL length is limited to 500 characters
- Input sanitization prevents injection attacks

## Performance Features

- Efficient pagination with no payload regeneration
- Batch UI updates for smooth performance
- Configurable page sizes for different use cases
- Keyboard shortcuts for power users
