# Thông báo Windows (góc phải màn hình) cho anh: có video chờ duyệt trong app Quản lý Fanpage.
# Gọi: powershell -NoProfile -ExecutionPolicy Bypass -File bao_anh.ps1 -TieuDe "..." -NoiDung "..."
param([string]$TieuDe = "Quản lý Fanpage", [string]$NoiDung = "Có video chờ anh duyệt")
$null = [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
$null = [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
function Esc([string]$s) { [Security.SecurityElement]::Escape($s) }
$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml("<toast duration='long'><visual><binding template='ToastGeneric'><text>$(Esc $TieuDe)</text><text>$(Esc $NoiDung)</text></binding></visual></toast>")
# AppId của Windows PowerShell – luôn có sẵn, không cần đăng ký
$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show((New-Object Windows.UI.Notifications.ToastNotification $xml))
