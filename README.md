# Solar Expo Myanmar ☀️

A high-fidelity, next-generation digital platform designed for the Solar Energy sector in Myanmar. Built with a focus on mobile-first interaction and aesthetic excellence, the project features a cutting-edge **iOS 26** inspired design language.

## ✨ Features

- **Dynamic Island Header**: Ultra-blurred glassmorphism top navigation with interactive scaling.
- **Bento Grid Layouts**: Content organized in modern, soft-radius "Bento" cards (32px) for a premium feel.
- **Liquid Morph Navigation**: Floating bottom navigation bar with safe-area support and smooth transitions.
- **Mobile-First Experience**: Optimized for handheld devices with a centered, high-fidelity app container.
- **Exhibitor Ecosystem**: Detailed booth profiles, video feeds, and real-time interaction capabilities.
- **Advanced Depth System**: Custom elevation tokens using multi-layered shadows and native-feeling blurs.

## 🚀 Tech Stack

- **Backend**: Django (Python 3.x)
- **Frontend**: Vanilla CSS (Next-Gen UI), Bootstrap 5 (Base Utilities/Layout)
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Icons**: Bootstrap Icons

## 🛠️ Getting Started

### Prerequisites
- Python 3.10+
- `pip` or `uv`

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/solar-expo-myanmar.git
   cd solar-expo-myanmar
   ```

2. **Set up a virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On macOS/Linux
   # or
   .venv\Scripts\activate     # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**:
   Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```

5. **Run Migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Start the Development Server**:
   ```bash
   python manage.py runserver
   ```

Visit `http://127.0.0.1:8000` in your browser.

## 🎨 Design System

The project uses a custom design system defined in `static/core/style.css`. Key tokens include:
- `--ios-blue`: #007AFF (Primary Action)
- `--ios-amber`: #FF9F0A (Highlight)
- `--radius-xl`: 32px (Bento Cards)
- `--glass-blur`: 24px saturate(180%)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
