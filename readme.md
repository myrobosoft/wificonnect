# فایل کامل `readme.md` (بدون توضیحات من)

```markdown
# WiFiConnect (Raspberry Pi WiFi Manager)

> یک مدیر WiFi گرافیکی سبک‌وزن برای Raspberry Pi، با پشتیبانی دو زبانه فارسی/انگلیسی، ساخته شده برای سناریوهایی که رابط گرافیکی سیستم به طور کامل وجود ندارد یا به راحتی از کار می‌افتد.
>
> A lightweight graphical WiFi manager for Raspberry Pi, with Persian/English bilingual support. Built for scenarios where the system GUI is missing or unreliable.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi%20%7C%20ARM64-red)](https://www.raspberrypi.com/)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)

---

## 📑 فهرست مطالب / Table of Contents

- [🇮🇷 فارسی](#-فارسی)
  - [چرا این پروژه ساخته شد؟](#چرا-این-پروژه-ساخته-شد)
  - [ویژگی‌ها](#ویژگیها)
  - [پیش‌نیازها](#پیشنیازها)
  - [نصب](#نصب)
  - [اجرا](#اجرا)
  - [حذف نصب](#حذف-نصب)
  - [مجوز](#مجوز)
- [🇬🇧 English](#-english)
  - [Why This Project?](#why-this-project)
  - [Features](#features)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Usage](#usage)
  - [Uninstallation](#uninstallation)
  - [License](#license)
- [📦 Creating a Release](#-creating-a-release)
- [🤝 Contributing](#-contributing)
- [💬 Support](#-support)
- [🙏 Acknowledgements](#-acknowledgements)

---

## 🇮🇷 فارسی

### چرا این پروژه ساخته شد؟

در استفاده واقعی، با مشکلات رایجی در مدیریت WiFi در Raspberry Pi مواجه شدیم:

- **رابط گرافیکی سیستم ناپایدار است**: در برخی نسخه‌های Raspberry Pi OS (به ویژه Bookworm و نسخه‌های بعدی با محیط Wayland/Wayfire)، رابط گرافیکی مدیریت شبکه سیستم ممکن است به دلیل به‌روزرسانی یا دلایل ناشناخته ناپدید شود، و کاربران نمی‌توانند از طریق رابط گرافیکی معمول WiFi را مدیریت کنند.
- **محیط‌های بدون رابط گرافیکی یا با رابط گرافیکی ناقص**: هنگام استفاده از Raspberry Pi OS Lite، یا زمانی که رابط گرافیکی سیستم خراب است، مدیریت WiFi با خط فرمان آستانه ورود بالایی دارد و برای کاربران عادی مناسب نیست.
- **رابط خط فرمان دوست‌پذیر نیست**: اگرچه `nmcli` قدرتمند است، اما به خاطر سپردن دستورات و پارامترها برای کاربران غیرحرفه‌ای دشوار است.
- **پشتیبانی ضعیف از فارسی**: ابزارهای موجود رابط فارسی ندارند و مشکلات نمایش راست به چپ (RTL) و اتصال حروف را حل نکرده‌اند.

بنابراین ما **WiFiConnect** را توسعه دادیم: یک برنامه مدیریت WiFi مستقل با رابط گرافیکی Tkinter، که نیازی به وابستگی به رابط گرافیکی سیستم ندارد، پس از نصب می‌توان آن را به طور مستقل اجرا کرد، و در رابط کاربری فارسی نمایش صحیح RTL و اتصال حروف را فراهم می‌کند.

### ویژگی‌ها

- ✅ **رابط گرافیکی مستقل**: بر اساس Tkinter، پس از نصب نیازی به رابط گرافیکی سیستم ندارد، در محیط‌های بدون رابط گرافیکی یا با رابط گرافیکی ناقص قابل استفاده است.
- ✅ **پشتیبانی دو زبانه**: رابط فارسی (RTL + اتصال حروف) و انگلیسی، تغییر یک‌کلیکی.
- ✅ **اسکن و اتصال**: نمایش لیست شبکه‌های WiFi اطراف، مرتب‌سازی بر اساس قدرت سیگنال، پشتیبانی از اتصال با رمز عبور.
- ✅ **نمایش وضعیت اتصال**: به طور همزمان وضعیت اتصال Ethernet و WiFi و آدرس IP را نمایش می‌دهد.
- ✅ **بسته‌بندی و توزیع آسان**: فایل اجرایی مستقل تولید شده با PyInstaller، بسته‌بندی شده به صورت `.deb`، پشتیبانی از نصب و حذف یک‌کلیکی.

### پیش‌نیازها

| مورد | نیازمندی |
|------|----------|
| سیستم عامل | Raspberry Pi OS (Bookworm / Bullseye) یا Debian مبتنی بر ARM64 |
| سخت‌افزار | Raspberry Pi 3/4/5/Zero 2 W (سازگار با ARM64) |
| وابستگی‌های زمان اجرا | NetworkManager (`nmcli`)، Python 3، Tkinter |
| وابستگی‌های ساخت | PyInstaller، `dpkg-deb` |

### نصب

#### روش اول: دریافت بسته `.deb` از Releases (توصیه می‌شود)

1. به صفحه [Releases](https://github.com/myrobosoft/wificonnect/releases) بروید
2. آخرین فایل `.deb` را دانلود کنید (مثلاً `wifi-manager_1.0.0_arm64.deb`)
3. در ترمینال Raspberry Pi نصب کنید:

```bash
sudo dpkg -i wifi-manager_1.0.0_arm64.deb
```

4. در صورت بروز مشکل وابستگی:

```bash
sudo apt --fix-broken install
```

#### روش دوم: ساخت و نصب از کد منبع

```bash
# 1. کلون کردن مخزن
git clone https://github.com/myrobosoft/wificonnect.git
cd wificonnect

# 2. نصب وابستگی‌های زمان اجرا
sudo apt update
sudo apt install -y python3-tk python3-pip network-manager

# 3. نصب کتابخانه‌های پردازش فارسی (اختیاری، برای نمایش صحیح فارسی)
pip3 install arabic-reshaper python-bidi

# 4. نصب PyInstaller
pip3 install pyinstaller

# 5. تولید فایل اجرایی
pyinstaller --onefile --windowed --name wifi-manager wifi_gui.py

# 6. بسته‌بندی به صورت .deb
mkdir -p wifi-pkg/DEBIAN wifi-pkg/usr/bin wifi-pkg/usr/share/applications
cp dist/wifi-manager wifi-pkg/usr/bin/
chmod +x wifi-pkg/usr/bin/wifi-manager

cat > wifi-pkg/DEBIAN/control << 'EOF'
Package: wifi-manager
Version: 1.0.0
Section: net
Priority: optional
Architecture: arm64
Maintainer: myrobosoft
Description: WiFi Manager GUI for Raspberry Pi
 A bilingual (Persian/English) graphical WiFi manager for Raspberry Pi.
EOF

cat > wifi-pkg/usr/share/applications/wifi-manager.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=WiFi Manager
Name[fa]=مدیر WiFi
Exec=/usr/bin/wifi-manager
Icon=network-wireless
Terminal=false
Categories=Network;Utility;
StartupWMClass=WiFiManager
EOF

dpkg-deb --root-owner-group --build wifi-pkg/ wifi-manager_1.0.0_arm64.deb
sudo dpkg -i wifi-manager_1.0.0_arm64.deb
```

### اجرا

پس از نصب، سه روش اجرا وجود دارد:

1. **منوی برنامه‌ها**: در منوی "Network" یا "Utility" آیکون "WiFi Manager" را پیدا کرده و روی آن کلیک کنید.
2. **خط فرمان**:
   ```bash
   wifi-manager
   ```
3. **اجرای مستقیم پایتون** (در حالت توسعه):
   ```bash
   python3 wifi_gui.py
   ```

> **نکته**: اگر آیکون برنامه در پنل/نوار وظیفه ظاهر نشد، به دلیل محدودیت پروتکل tray در محیط Wayland سیستم است. برنامه همچنان به طور عادی قابل استفاده است و عملکرد مدیریت WiFi تحت تأثیر قرار نمی‌گیرد.

### حذف نصب

```bash
sudo apt remove wifi-manager
```

### مجوز

این پروژه تحت مجوز [MIT](LICENSE) منتشر شده است.

---

## 🇬🇧 English

### Why This Project?

In real-world usage, we kept running into common problems managing WiFi on Raspberry Pi:

- **Unstable system GUI**: On certain Raspberry Pi OS versions (especially Bookworm and later with the Wayland/Wayfire desktop), the system network management GUI can disappear after updates or for unknown reasons, leaving users unable to manage WiFi through the normal graphical interface.
- **Headless or GUI-less environments**: When using Raspberry Pi OS Lite, or when the desktop environment is broken, managing WiFi via the command line has a high barrier to entry for regular users.
- **Unfriendly CLI**: While `nmcli` is powerful, memorizing commands and parameters is not practical for non-technical users.
- **Poor Persian support**: Existing tools have no Persian interface and do not handle RTL (right-to-left) rendering or character shaping.

So we built **WiFiConnect**: a standalone graphical WiFi manager built with Tkinter that does not depend on the system GUI, can be launched independently after installation, and renders Persian correctly with proper RTL and character shaping.

### Features

- ✅ **Standalone GUI**: Built on Tkinter. Works even when the system desktop environment is missing or broken.
- ✅ **Bilingual UI**: Persian (RTL + shaping) and English, switchable with one click.
- ✅ **Scan & Connect**: Lists nearby WiFi networks sorted by signal strength, supports password-protected connections.
- ✅ **Connection Status**: Displays Ethernet and WiFi connection status plus IP addresses.
- ✅ **Easy Packaging**: PyInstaller produces a standalone executable, packaged as `.deb` for one-step install/uninstall.

### Prerequisites

| Item | Requirement |
|------|-------------|
| OS | Raspberry Pi OS (Bookworm / Bullseye) or Debian-based ARM64 |
| Hardware | Raspberry Pi 3/4/5/Zero 2 W (ARM64 compatible) |
| Runtime deps | NetworkManager (`nmcli`), Python 3, Tkinter |
| Build deps | PyInstaller, `dpkg-deb` |

### Installation

#### Option 1: Download `.deb` from Releases (Recommended)

1. Go to the [Releases](https://github.com/myrobosoft/wificonnect/releases) page
2. Download the latest `.deb` file (e.g., `wifi-manager_1.0.0_arm64.deb`)
3. Install on your Raspberry Pi:

```bash
sudo dpkg -i wifi-manager_1.0.0_arm64.deb
```

4. If dependency issues occur:

```bash
sudo apt --fix-broken install
```

#### Option 2: Build & Install from Source

```bash
# 1. Clone the repository
git clone https://github.com/myrobosoft/wificonnect.git
cd wificonnect

# 2. Install runtime dependencies
sudo apt update
sudo apt install -y python3-tk python3-pip network-manager

# 3. Install Persian text shaping libraries (optional, for correct Persian rendering)
pip3 install arabic-reshaper python-bidi

# 4. Install PyInstaller
pip3 install pyinstaller

# 5. Build the executable
pyinstaller --onefile --windowed --name wifi-manager wifi_gui.py

# 6. Package as .deb
mkdir -p wifi-pkg/DEBIAN wifi-pkg/usr/bin wifi-pkg/usr/share/applications
cp dist/wifi-manager wifi-pkg/usr/bin/
chmod +x wifi-pkg/usr/bin/wifi-manager

cat > wifi-pkg/DEBIAN/control << 'EOF'
Package: wifi-manager
Version: 1.0.0
Section: net
Priority: optional
Architecture: arm64
Maintainer: myrobosoft
Description: WiFi Manager GUI for Raspberry Pi
 A bilingual (Persian/English) graphical WiFi manager for Raspberry Pi.
EOF

cat > wifi-pkg/usr/share/applications/wifi-manager.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=WiFi Manager
Name[fa]=مدیر WiFi
Exec=/usr/bin/wifi-manager
Icon=network-wireless
Terminal=false
Categories=Network;Utility;
StartupWMClass=WiFiManager
EOF

dpkg-deb --root-owner-group --build wifi-pkg/ wifi-manager_1.0.0_arm64.deb
sudo dpkg -i wifi-manager_1.0.0_arm64.deb
```

### Usage

After installation, you can launch the app in three ways:

1. **Application Menu**: Look for "WiFi Manager" under "Network" or "Utility".
2. **Terminal**:
   ```bash
   wifi-manager
   ```
3. **Direct Python execution** (for development):
   ```bash
   python3 wifi_gui.py
   ```

> **Note**: If the app icon does not appear in the panel/taskbar, this is due to tray protocol limitations in the Wayland desktop. The app remains fully functional and WiFi management is unaffected.

### Uninstallation

```bash
sudo apt remove wifi-manager
```

### License

This project is released under the [MIT License](LICENSE).

---

## 📦 Creating a Release

### For maintainers (English)

To publish a new version:

1. Build the `.deb` package (see installation instructions above, or run `./build-deb.sh`)
2. Go to GitHub → Releases → "Draft a new release"
3. Create a new tag (e.g., `v1.0.0`)
4. Upload the `.deb` file as a release asset
5. Publish the release

Users can then download and install directly from the Releases page.

### برای نگه‌دارندگان (فارسی)

برای انتشار نسخه جدید:

1. بسته `.deb` را بسازید (دستورات نصب از منبع را ببینید، یا `./build-deb.sh` را اجرا کنید)
2. به GitHub → Releases → "Draft a new release" بروید
3. یک تگ جدید بسازید (مثلاً `v1.0.0`)
4. فایل `.deb` را به عنوان asset آپلود کنید
5. Release را منتشر کنید

---

## 🤝 Contributing

### مشارکت (فارسی)

از مشارکت شما استقبال می‌کنیم! برای مشارکت:

1. مخزن را Fork کنید
2. یک شاخه ویژگی بسازید (`git checkout -b feature/amazing-feature`)
3. تغییرات را کامیت کنید (`git commit -m 'Add some amazing feature'`)
4. به شاخه push کنید (`git push origin feature/amazing-feature`)
5. یک Pull Request باز کنید

برای گزارش باگ یا درخواست ویژگی جدید، لطفاً یک [issue](https://github.com/myrobosoft/wificonnect/issues) باز کنید.

### Contributing (English)

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

For bug reports and feature requests, please open an [issue](https://github.com/myrobosoft/wificonnect/issues).

---

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/myrobosoft/wificonnect/issues)
- **پشتیبانی**: برای گزارش مشکل یا سؤال، لطفاً در بخش [Issues](https://github.com/myrobosoft/wificonnect/issues) مطرح کنید.

---

## 🙏 Acknowledgements

- [NetworkManager](https://networkmanager.dev/) — underlying network management
- [PyInstaller](https://pyinstaller.org/) — standalone executable packaging
- [arabic-reshaper](https://github.com/mpcabd/python-arabic-reshaper) & [python-bidi](https://github.com/MeirKohler/python-bidi) — Persian text shaping and RTL support

---

**Made with ❤️ for the Raspberry Pi community**
```