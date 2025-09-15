# Vaidyamitra - Your Healthcare Companion

Vaidyamitra is a modern healthcare platform that connects patients with doctors, provides health information, and offers various medical services. This platform is designed to be accessible, user-friendly, and available in multiple languages.

## Features

- **Multi-language Support**: English and Hindi support with easy language switching
- **Responsive Design**: Works on all devices from mobile to desktop
- **Progressive Web App (PWA)**: Installable on devices and works offline
- **Dark/Light Mode**: User preference-based theming
- **Modern UI/UX**: Clean, accessible, and intuitive interface
- **Doctor Search**: Find doctors by specialty and location
- **Health Schemes**: Information about government health schemes
- **Online Consultation**: Book appointments with healthcare providers

## Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript
- **Backend**: Python (Flask)
- **Database**: SQLite
- **Libraries & Frameworks**:
  - AOS (Animate On Scroll)
  - Font Awesome
  - Google Fonts (Poppins, Inter, Noto Sans Devanagari)
  - Bootstrap 5

## Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Node.js and npm (for frontend assets)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/vaidyamitra.git
   cd vaidyamitra
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory with the following content:
   ```
   FLASK_APP=app.py
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   OPENAI_API_KEY=your-openai-api-key
   ```

5. **Initialize the database**
   ```bash
   flask init-db
   ```

6. **Run the development server**
   ```bash
   flask run
   ```

7. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Project Structure

```
vaidyamitra/
├── app.py                  # Main application file
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── static/                 # Static files (CSS, JS, images)
│   ├── css/               # Stylesheets
│   ├── js/                # JavaScript files
│   └── images/            # Image assets
├── templates/             # HTML templates
│   ├── base.html          # Base template
│   ├── index.html         # Home page
│   └── ...               # Other templates
└── database.db           # SQLite database
```

## Deployment

### Production
For production deployment, consider using:
- **WSGI Server**: Gunicorn or uWSGI
- **Reverse Proxy**: Nginx or Apache
- **Platform**: AWS, Google Cloud, or Heroku

Example with Gunicorn and Nginx:
```bash
# Install Gunicorn
pip install gunicorn

# Run Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Contributing

1. Fork the repository
2. Create a new branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Flask](https://flask.palletsprojects.com/) - The web framework used
- [AOS](https://michalsnik.github.io/aos/) - Animate On Scroll library
- [Font Awesome](https://fontawesome.com/) - Icons
- [Google Fonts](https://fonts.google.com/) - Typography

## Contact

For any questions or feedback, please contact us at [contact@vaidyamitra.com](mailto:contact@vaidyamitra.com)
