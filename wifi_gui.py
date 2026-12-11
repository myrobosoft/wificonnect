#!/usr/bin/env python3
"""
WiFi Manager GUI for Raspberry Pi
پشتیبانی کامل از فارسی (RTL) و انگلیسی
سازگار با PyInstaller و Raspberry Pi OS (Bookworm / Wayland / X11)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
import sys
import re

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    RTL_SUPPORT = True
except ImportError:
    RTL_SUPPORT = False


# ---------- توابع کمکی ----------

def run_cmd(cmd, timeout=20):
    """اجرای دستور shell و برگرداندن (خروجی, کد بازگشت)"""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        return result.stdout.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "", -1
    except Exception as e:
        return str(e), -1


def fa(text):
    """اصلاح متن فارسی برای نمایش صحیح در Tkinter (RTL + shaping)"""
    if not RTL_SUPPORT:
        return text
    try:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text


def has_persian(text):
    """بررسی وجود حروف فارسی/عربی در متن"""
    return bool(re.search(r'[\u0600-\u06FF]', text))


# ---------- سیستم ترجمه ----------

TRANSLATIONS = {
    "fa": {
        "title": "مدیر WiFi - رزبری پای",
        "status_frame": "وضعیت اتصال فعلی",
        "lan_connected": "✔ LAN متصل — {} — {}",
        "lan_disconnected": "✘ LAN متصل نیست",
        "wifi_connected": "✔ WiFi متصل — {} — {}",
        "wifi_disconnected": "✘ WiFi متصل نیست",
        "no_ip": "بدون IP",
        "checking": "در حال بررسی...",
        "refresh": "به‌روزرسانی وضعیت",
        "rescan": "اسکن مجدد شبکه‌ها",
        "wifi_frame": "شبکه‌های WiFi موجود",
        "col_num": "#",
        "col_ssid": "نام شبکه",
        "col_signal": "سیگنال",
        "col_status": "وضعیت",
        "connected": "متصل",
        "scan_btn": "🔄 اسکن مجدد",
        "connect_btn": "🔗 اتصال به شبکه انتخاب‌شده",
        "ready": "آماده",
        "scanning": "در حال اسکن شبکه‌ها...",
        "found_n": "{} شبکه پیدا شد",
        "status_updated": "وضعیت به‌روزرسانی شد",
        "connecting": "در حال اتصال به {}...",
        "connecting_pw": "در حال اتصال با رمز به {}...",
        "connect_failed": "اتصال ناموفق",
        "select_warn": "لطفاً یک شبکه انتخاب کنید.",
        "already_connected": "شما همین حالا به «{}» متصل هستید.",
        "password_title": "رمز عبور برای {}",
        "password_prompt": "رمز عبور «{}» را وارد کنید:",
        "empty_password": "رمز عبور خالی است.",
        "connect": "اتصال",
        "success_title": "موفق",
        "success_msg": "با موفقیت به «{}» متصل شدید.",
        "error_title": "خطا",
        "error_msg": "اتصال به «{}» ناموفق بود.\n{}",
        "lang_btn": "English",
        "warning_title": "هشدار",
    },
    "en": {
        "title": "WiFi Manager - Raspberry Pi",
        "status_frame": "Current Connection Status",
        "lan_connected": "✔ LAN connected — {} — {}",
        "lan_disconnected": "✘ LAN not connected",
        "wifi_connected": "✔ WiFi connected — {} — {}",
        "wifi_disconnected": "✘ WiFi not connected",
        "no_ip": "no IP",
        "checking": "Checking...",
        "refresh": "Refresh Status",
        "rescan": "Rescan Networks",
        "wifi_frame": "Available WiFi Networks",
        "col_num": "#",
        "col_ssid": "SSID",
        "col_signal": "Signal",
        "col_status": "Status",
        "connected": "Connected",
        "scan_btn": "🔄 Rescan",
        "connect_btn": "🔗 Connect to Selected",
        "ready": "Ready",
        "scanning": "Scanning networks...",
        "found_n": "{} networks found",
        "status_updated": "Status updated",
        "connecting": "Connecting to {}...",
        "connecting_pw": "Connecting with password to {}...",
        "connect_failed": "Connection failed",
        "select_warn": "Please select a network.",
        "already_connected": "You are already connected to \"{}\".",
        "password_title": "Password for {}",
        "password_prompt": "Enter password for \"{}\":",
        "empty_password": "Password is empty.",
        "connect": "Connect",
        "success_title": "Success",
        "success_msg": "Successfully connected to \"{}\".",
        "error_title": "Error",
        "error_msg": "Failed to connect to \"{}\".\n{}",
        "lang_btn": "فارسی",
        "warning_title": "Warning",
    },
}


# ---------- گرفتن وضعیت اتصال ----------

def get_connection_status():
    """برگرداندن وضعیت LAN و WiFi"""
    status = {"eth": None, "wifi": None}
    out, rc = run_cmd("nmcli -t -f DEVICE,TYPE,STATE,CONNECTION device status")
    if rc != 0 or not out:
        return status

    for line in out.split("\n"):
        if not line.strip():
            continue
        parts = line.split(":")
        if len(parts) < 4:
            continue
        dev, typ, state = parts[0], parts[1], parts[2]
        conn = ":".join(parts[3:])
        if state != "connected":
            continue
        ip_out, _ = run_cmd(
            "ip -4 addr show {} | awk '/inet /{{print $2; exit}}'".format(dev)
        )
        info = {"dev": dev, "conn": conn, "ip": ip_out}
        if typ == "ethernet":
            status["eth"] = info
        elif typ == "wifi":
            status["wifi"] = info
    return status


# ---------- اسکن شبکه‌های WiFi ----------

def scan_wifi():
    """برگرداندن لیستی از دیکشنری‌های {ssid, signal}"""
    run_cmd("nmcli device wifi rescan", timeout=10)
    time.sleep(4)

    ssid_out, rc1 = run_cmd("nmcli -g SSID device wifi list")
    sig_out, rc2 = run_cmd("nmcli -g SIGNAL device wifi list")
    if rc1 != 0 or rc2 != 0:
        return []

    ssids = ssid_out.split("\n") if ssid_out else []
    signals = sig_out.split("\n") if sig_out else []
    if len(ssids) != len(signals):
        return []

    networks = {}
    for ssid, sig_str in zip(ssids, signals):
        ssid = ssid.strip()
        if not ssid:
            continue
        try:
            sig = int(sig_str.strip())
        except ValueError:
            sig = -1
        if ssid not in networks or sig > networks[ssid]:
            networks[ssid] = sig

    result = [{"ssid": k, "signal": v} for k, v in networks.items()]
    result.sort(key=lambda x: x["signal"], reverse=True)
    return result


# ---------- کلاس اصلی برنامه ----------

class WiFiManagerApp:
    def __init__(self, root):
        self.root = root
        self.lang = "fa"
        self.current_ssid = ""
        self.networks = []

        # تنظیم WM_CLASS برای هماهنگی با StartupWMClass در .desktop
        try:
            self.root.wm_class("WiFiManager", "WiFiManager")
        except Exception:
            pass

        self._build_ui()
        self.refresh_status()

    # ---------- ترجمه ----------

    def t(self, key, *args):
        """ترجمه + اعمال RTL در صورت وجود حروف فارسی"""
        text = TRANSLATIONS[self.lang].get(key, key)
        if args:
            text = text.format(*args)
        if has_persian(text):
            return fa(text)
        return text

    # ---------- ساخت رابط ----------

    def _build_ui(self):
        self.root.geometry("720x620")
        self.root.minsize(620, 500)

        # هدر با دکمه زبان
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=(8, 0))

        self.lang_btn = ttk.Button(
            header,
            text=self.t("lang_btn"),
            command=self.toggle_lang,
        )
        self.lang_btn.pack(side="right")

        # --- وضعیت اتصال ---
        self.status_frame = ttk.LabelFrame(
            self.root, text=self.t("status_frame"), padding=10
        )
        self.status_frame.pack(fill="x", padx=10, pady=5)

        self.eth_label = ttk.Label(
            self.status_frame, text=self.t("checking"), anchor="e"
        )
        self.eth_label.pack(anchor="e", fill="x")

        self.wifi_label = ttk.Label(
            self.status_frame, text=self.t("checking"), anchor="e"
        )
        self.wifi_label.pack(anchor="e", fill="x")

        btn_row = ttk.Frame(self.status_frame)
        btn_row.pack(anchor="e", pady=5)

        self.refresh_btn = ttk.Button(
            btn_row, text=self.t("refresh"), command=self.refresh_status
        )
        self.refresh_btn.pack(side="right", padx=2)

        self.rescan_btn = ttk.Button(
            btn_row, text=self.t("rescan"), command=self.scan_networks
        )
        self.rescan_btn.pack(side="right", padx=2)

        # --- شبکه‌ها ---
        self.wifi_frame = ttk.LabelFrame(
            self.root, text=self.t("wifi_frame"), padding=10
        )
        self.wifi_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("num", "ssid", "signal", "status")
        self.tree = ttk.Treeview(
            self.wifi_frame, columns=columns, show="headings", height=12
        )
        self.tree.heading("num", text=self.t("col_num"))
        self.tree.heading("ssid", text=self.t("col_ssid"))
        self.tree.heading("signal", text=self.t("col_signal"))
        self.tree.heading("status", text=self.t("col_status"))

        self.tree.column("num", width=50, anchor="center")
        self.tree.column("ssid", width=300, anchor="e")
        self.tree.column("signal", width=180, anchor="center")
        self.tree.column("status", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(
            self.wifi_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.connect_selected())
        self.tree.tag_configure("current", background="#e0ffe0")

        # --- دکمه‌های عملیات ---
        self.btn_frame = ttk.Frame(self.root)
        self.btn_frame.pack(fill="x", padx=10, pady=5)

        self.scan_btn = ttk.Button(
            self.btn_frame, text=self.t("scan_btn"), command=self.scan_networks
        )
        self.scan_btn.pack(side="left", padx=5)

        self.connect_btn = ttk.Button(
            self.btn_frame,
            text=self.t("connect_btn"),
            command=self.connect_selected,
        )
        self.connect_btn.pack(side="left", padx=5)

        # --- نوار وضعیت ---
        self.status_var = tk.StringVar(value=self.t("ready"))
        self.status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief="sunken",
            anchor="e",
        )
        self.status_bar.pack(fill="x", side="bottom")

        self.root.title(self.t("title"))

    # ---------- تغییر زبان ----------

    def toggle_lang(self):
        self.lang = "en" if self.lang == "fa" else "fa"
        self._update_texts()

    def _update_texts(self):
        """به‌روزرسانی همه متن‌ها بعد از تغییر زبان"""
        self.root.title(self.t("title"))
        self.lang_btn.config(text=self.t("lang_btn"))
        self.status_frame.config(text=self.t("status_frame"))
        self.wifi_frame.config(text=self.t("wifi_frame"))
        self.refresh_btn.config(text=self.t("refresh"))
        self.rescan_btn.config(text=self.t("rescan"))
        self.scan_btn.config(text=self.t("scan_btn"))
        self.connect_btn.config(text=self.t("connect_btn"))

        anchor = "e" if self.lang == "fa" else "w"
        self.eth_label.config(anchor=anchor)
        self.wifi_label.config(anchor=anchor)
        self.status_bar.config(anchor=anchor)

        self.tree.heading("num", text=self.t("col_num"))
        self.tree.heading("ssid", text=self.t("col_ssid"))
        self.tree.heading("signal", text=self.t("col_signal"))
        self.tree.heading("status", text=self.t("col_status"))
        self.tree.column("ssid", anchor=anchor)

        self.refresh_status()
        if self.networks:
            self._update_tree(self.networks)
        else:
            self.status_var.set(self.t("ready"))

    # ---------- وضعیت اتصال ----------

    def refresh_status(self):
        status = get_connection_status()

        if status["eth"]:
            eth = status["eth"]
            ip = eth["ip"] if eth["ip"] else self.t("no_ip")
            self.eth_label.config(
                text=self.t("lan_connected", eth["dev"], ip),
                foreground="green",
            )
        else:
            self.eth_label.config(
                text=self.t("lan_disconnected"), foreground="red"
            )

        if status["wifi"]:
            wifi = status["wifi"]
            self.current_ssid = wifi["conn"]
            ip = wifi["ip"] if wifi["ip"] else self.t("no_ip")
            self.wifi_label.config(
                text=self.t("wifi_connected", wifi["conn"], ip),
                foreground="green",
            )
        else:
            self.current_ssid = ""
            self.wifi_label.config(
                text=self.t("wifi_disconnected"), foreground="red"
            )

        self.status_var.set(self.t("status_updated"))

    # ---------- اسکن ----------

    def scan_networks(self):
        self.scan_btn.config(state="disabled")
        self.status_var.set(self.t("scanning"))

        def _scan():
            nets = scan_wifi()
            self.root.after(0, lambda: self._after_scan(nets))

        threading.Thread(target=_scan, daemon=True).start()

    def _after_scan(self, nets):
        """بعد از پایان اسکن: اول وضعیت، بعد جدول"""
        self.refresh_status()
        self._update_tree(nets)

    def _update_tree(self, nets):
        """به‌روزرسانی جدول با current_ssid تازه"""
        status = get_connection_status()
        if status["wifi"]:
            self.current_ssid = status["wifi"]["conn"]
        else:
            self.current_ssid = ""

        self.networks = nets
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, net in enumerate(self.networks, 1):
            sig = net["signal"]
            if sig >= 0:
                bar_len = min(sig // 10, 10)
                bar = "█" * bar_len + "░" * (10 - bar_len)
                sig_text = "{:3d}% {}".format(sig, bar)
            else:
                sig_text = "  ?  "

            is_current = net["ssid"] == self.current_ssid
            status_text = self.t("connected") if is_current else ""

            self.tree.insert(
                "",
                "end",
                values=(i, net["ssid"], sig_text, status_text),
                tags=("current",) if is_current else (),
            )

        self.scan_btn.config(state="normal")
        self.status_var.set(self.t("found_n", len(self.networks)))

    # ---------- اتصال ----------

    def connect_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                self.t("warning_title"), self.t("select_warn")
            )
            return

        values = self.tree.item(selected[0], "values")
        ssid = values[1]

        if ssid == self.current_ssid:
            messagebox.showinfo(
                self.t("title"), self.t("already_connected", ssid)
            )
            return

        self._do_connect(ssid)

    def _do_connect(self, ssid):
        self.status_var.set(self.t("connecting", ssid))

        def _connect():
            out, rc = run_cmd(
                'nmcli device wifi connect "{}"'.format(ssid), timeout=20
            )
            if rc == 0:
                self.root.after(0, lambda: self._on_connect_success(ssid))
            else:
                self.root.after(0, lambda: self._ask_password(ssid))

        threading.Thread(target=_connect, daemon=True).start()

    def _ask_password(self, ssid):
        pw_win = tk.Toplevel(self.root)
        pw_win.title(self.t("password_title", ssid))
        pw_win.geometry("400x170")
        pw_win.transient(self.root)
        pw_win.grab_set()

        ttk.Label(
            pw_win, text=self.t("password_prompt", ssid), anchor="e"
        ).pack(pady=10, fill="x", padx=10)

        pw_var = tk.StringVar()
        entry = ttk.Entry(pw_win, textvariable=pw_var, show="*", width=40)
        entry.pack(pady=5)
        entry.focus()

        def do_connect():
            password = pw_var.get()
            if not password:
                messagebox.showwarning(
                    self.t("warning_title"),
                    self.t("empty_password"),
                    parent=pw_win,
                )
                return
            pw_win.destroy()
            self._connect_with_password(ssid, password)

        ttk.Button(pw_win, text=self.t("connect"), command=do_connect).pack(
            pady=10
        )
        pw_win.bind("<Return>", lambda e: do_connect())

    def _connect_with_password(self, ssid, password):
        self.status_var.set(self.t("connecting_pw", ssid))

        def _connect():
            out, rc = run_cmd(
                'nmcli device wifi connect "{}" password "{}"'.format(
                    ssid, password
                ),
                timeout=25,
            )
            if rc == 0:
                self.root.after(0, lambda: self._on_connect_success(ssid))
            else:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        self.t("error_title"),
                        self.t("error_msg", ssid, out),
                    ),
                )
                self.root.after(
                    0, lambda: self.status_var.set(self.t("connect_failed"))
                )

        threading.Thread(target=_connect, daemon=True).start()

    def _on_connect_success(self, ssid):
        messagebox.showinfo(
            self.t("success_title"), self.t("success_msg", ssid)
        )
        # تأخیر کوچک تا nmcli وضعیت را به‌روز کند، سپس refresh + rescan
        self.root.after(1500, self._post_connect_refresh)

    def _post_connect_refresh(self):
        self.refresh_status()
        self.scan_networks()


# ---------- اجرا ----------

def check_dependencies():
    rc = subprocess.run(
        "command -v nmcli", shell=True, capture_output=True
    ).returncode
    if rc != 0:
        return "nmcli نصب نیست. / nmcli is not installed."
    rc = subprocess.run(
        "systemctl is-active --quiet NetworkManager",
        shell=True,
        capture_output=True,
    ).returncode
    if rc != 0:
        return "NetworkManager فعال نیست. / NetworkManager is not running."
    return None


def main():
    err = check_dependencies()
    if err:
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Error", err)
            root.destroy()
        except Exception:
            print("Error: " + err, file=sys.stderr)
        sys.exit(1)

    root = tk.Tk()
    app = WiFiManagerApp(root)
    root.after(500, app.scan_networks)
    root.mainloop()


if __name__ == "__main__":
    main()