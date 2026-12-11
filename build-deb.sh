#!/bin/bash
#
# build-deb.sh — ساخت خودکار بسته .deb برای WiFiConnect
#
# استفاده:
#   ./build-deb.sh              # ساخت با نسخه پیش‌فرض (1.0.0)
#   ./build-deb.sh 1.0.1        # ساخت با نسخه مشخص
#
# پیش‌نیازها:
#   - Python 3 + venv فعال (برای PyInstaller)
#   - dpkg-deb (به‌طور پیش‌فرض در Debian/Ubuntu/Raspberry Pi OS نصب است)
#

set -euo pipefail

# ---------- تنظیمات ----------

PKG_NAME="wifi-manager"
APP_NAME="WiFi Manager"
VERSION="${1:-1.0.0}"
ARCH="arm64"
MAINTAINER="myrobosoft"
DESCRIPTION="WiFi Manager GUI for Raspberry Pi"
LONG_DESC="A bilingual (Persian/English) graphical WiFi manager for Raspberry Pi."
SCRIPT_NAME="wifi_gui.py"
BUILD_DIR="build-deb"
PKG_DIR="${BUILD_DIR}/wifi-pkg"
DEB_FILE="${PKG_NAME}_${VERSION}_${ARCH}.deb"

# رنگ‌ها برای خروجی
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# ---------- توابع کمکی ----------

info()  { echo -e "${BLUE}[INFO]${NC} $*"; }
ok()    { echo -e "${GREEN}[OK]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*" >&2; }

die() {
    error "$*"
    exit 1
}

# ---------- بررسی پیش‌نیازها ----------

info "بررسی پیش‌نیازها..."

# بررسی وجود فایل اصلی
if [ ! -f "$SCRIPT_NAME" ]; then
    die "فایل $SCRIPT_NAME پیدا نشد. لطفاً در پوشه پروژه اجرا کنید."
fi

# بررسی وجود PyInstaller
if ! command -v pyinstaller &>/dev/null; then
    warn "pyinstaller پیدا نشد. تلاش برای اجرا با python3 -m PyInstaller..."
    if ! python3 -c "import PyInstaller" &>/dev/null; then
        die "PyInstaller نصب نیست. اجرا کنید: pip install pyinstaller"
    fi
    PYINSTALLER_CMD="python3 -m PyInstaller"
else
    PYINSTALLER_CMD="pyinstaller"
fi

# بررسی وجود dpkg-deb
if ! command -v dpkg-deb &>/dev/null; then
    die "dpkg-deb پیدا نشد. این ابزار باید در Debian/Ubuntu/Raspberry Pi OS نصب باشد."
fi

ok "همه پیش‌نیازها موجودند."

# ---------- پاک‌سازی ساخت قبلی ----------

info "پاک‌سازی ساخت قبلی..."
rm -rf "$BUILD_DIR" build dist *.spec 2>/dev/null || true
mkdir -p "$BUILD_DIR"
ok "پاک‌سازی انجام شد."

# ---------- ساخت فایل اجرایی با PyInstaller ----------

info "ساخت فایل اجرایی با PyInstaller (ممکن است چند دقیقه طول بکشد)..."
$PYINSTALLER_CMD --onefile --windowed --name "$PKG_NAME" "$SCRIPT_NAME" \
    --distpath "${BUILD_DIR}/dist" \
    --workpath "${BUILD_DIR}/build" \
    --specpath "${BUILD_DIR}" \
    > "${BUILD_DIR}/pyinstaller.log" 2>&1 \
    || {
        error "PyInstaller شکست خورد. لاگ:"
        cat "${BUILD_DIR}/pyinstaller.log"
        exit 1
    }

if [ ! -f "${BUILD_DIR}/dist/${PKG_NAME}" ]; then
    die "فایل اجرایی ساخته نشد."
fi

ok "فایل اجرایی ساخته شد: ${BUILD_DIR}/dist/${PKG_NAME}"

# ---------- ساخت ساختار پوشه‌های Debian ----------

info "ساخت ساختار پوشه‌های Debian..."
mkdir -p "${PKG_DIR}/DEBIAN"
mkdir -p "${PKG_DIR}/usr/bin"
mkdir -p "${PKG_DIR}/usr/share/applications"
mkdir -p "${PKG_DIR}/usr/share/icons/hicolor/48x48/apps"

# کپی فایل اجرایی
cp "${BUILD_DIR}/dist/${PKG_NAME}" "${PKG_DIR}/usr/bin/${PKG_NAME}"
chmod 755 "${PKG_DIR}/usr/bin/${PKG_NAME}"

# کپی آیکون (اگر موجود بود)
if [ -f "icon.png" ]; then
    cp "icon.png" "${PKG_DIR}/usr/share/icons/hicolor/48x48/apps/${PKG_NAME}.png"
    ICON_NAME="${PKG_NAME}"
    info "آیکون اختصاصی استفاده شد."
else
    ICON_NAME="network-wireless"
    warn "فایل icon.png پیدا نشد. از آیکون سیستمی '$ICON_NAME' استفاده می‌شود."
fi

# ---------- فایل control ----------

info "ایجاد فایل control..."
cat > "${PKG_DIR}/DEBIAN/control" << EOF
Package: ${PKG_NAME}
Version: ${VERSION}
Section: net
Priority: optional
Architecture: ${ARCH}
Maintainer: ${MAINTAINER}
Depends: network-manager, python3, python3-tk
Recommends: fonts-vazirmatn
Description: ${DESCRIPTION}
 ${LONG_DESC}
EOF

# ---------- فایل postinst (اختیاری: به‌روزرسانی کش دسکتاپ) ----------

cat > "${PKG_DIR}/DEBIAN/postinst" << 'EOF'
#!/bin/sh
set -e
if [ -x /usr/bin/update-desktop-database ]; then
    update-desktop-database -q || true
fi
if [ -x /usr/bin/gtk-update-icon-cache ]; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor 2>/dev/null || true
fi
exit 0
EOF
chmod 755 "${PKG_DIR}/DEBIAN/postinst"

# ---------- فایل postrm ----------

cat > "${PKG_DIR}/DEBIAN/postrm" << 'EOF'
#!/bin/sh
set -e
if [ -x /usr/bin/update-desktop-database ]; then
    update-desktop-database -q || true
fi
if [ -x /usr/bin/gtk-update-icon-cache ]; then
    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor 2>/dev/null || true
fi
exit 0
EOF
chmod 755 "${PKG_DIR}/DEBIAN/postrm"

# ---------- فایل .desktop ----------

info "ایجاد فایل .desktop..."
cat > "${PKG_DIR}/usr/share/applications/${PKG_NAME}.desktop" << EOF
[Desktop Entry]
Type=Application
Name=${APP_NAME}
Name[fa]=مدیر WiFi
Comment=Manage WiFi connections on Raspberry Pi
Comment[fa]=مدیریت اتصالات WiFi در رزبری پای
Exec=/usr/bin/${PKG_NAME}
Icon=${ICON_NAME}
Terminal=false
Categories=Network;Utility;
StartupNotify=true
StartupWMClass=WiFiManager
EOF

# ---------- ساخت بسته .deb ----------

info "ساخت بسته .deb..."
dpkg-deb --root-owner-group --build "$PKG_DIR" "$DEB_FILE"

if [ ! -f "$DEB_FILE" ]; then
    die "ساخت بسته .deb شکست خورد."
fi

# ---------- نمایش اطلاعات بسته ----------

DEB_SIZE=$(du -h "$DEB_FILE" | cut -f1)

echo ""
echo "════════════════════════════════════════════════════════════"
ok "بسته با موفقیت ساخته شد!"
echo "════════════════════════════════════════════════════════════"
echo "  فایل:      $DEB_FILE"
echo "  نسخه:      $VERSION"
echo "  معماری:    $ARCH"
echo "  حجم:       $DEB_SIZE"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "برای نصب:"
echo "  sudo dpkg -i $DEB_FILE"
echo ""
echo "در صورت خطای وابستگی:"
echo "  sudo apt --fix-broken install"
echo ""
echo "برای حذف:"
echo "  sudo apt remove $PKG_NAME"
echo ""
echo "برای بررسی محتویات بسته:"
echo "  dpkg-deb -c $DEB_FILE"
echo "  dpkg-deb -I $DEB_FILE"
echo ""