# 🚀 راهنمای سریع راه‌اندازی

## مرحله 1: ساخت Repository در GitHub

1. به https://github.com/new بروید
2. نام repository: `railway-windows-desktop`
3. Description: `Windows Desktop with Kiro and Chrome on Railway`
4. Public یا Private انتخاب کنید
5. **Create repository** کلیک کنید

## مرحله 2: Push کردن کد

در همین پوشه این دستورات را اجرا کنید:

```bash
git remote set-url origin https://github.com/YOUR-USERNAME/railway-windows-desktop.git
git push -u origin main
```

**نکته**: `YOUR-USERNAME` را با نام کاربری GitHub خودتان جایگزین کنید.

## مرحله 3: دیپلوی روی Railway

1. به https://railway.app بروید
2. با GitHub وارد شوید
3. **New Project**
4. **Deploy from GitHub repo**
5. `railway-windows-desktop` را انتخاب کنید

## مرحله 4: تنظیم Variables

در داشبورد Railway، به **Variables** بروید:

```
VNC_PASSWORD=railway123
GITHUB_TOKEN=YOUR_GITHUB_TOKEN_HERE
GITHUB_REPO=YOUR-USERNAME/railway-windows-desktop
GIT_EMAIL=your@email.com
GIT_NAME=Your Name
```

## مرحله 5: فعال‌سازی Domain

1. **Settings** → **Networking** → **Generate Domain**
2. URL شما: `https://your-app.railway.app`

## دسترسی:

- دسکتاپ: `https://your-app.railway.app/vnc.html`
- پنل Backup: `https://your-app.railway.app:8080`

## ✅ تمام!

منتظر build بمانید (5-10 دقیقه) و از محیط دسکتاپ خود لذت ببرید!
