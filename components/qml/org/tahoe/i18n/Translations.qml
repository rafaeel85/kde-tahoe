// Tahoe runtime language switch (Turkish / English). Shared by every Tahoe QML app and plasmoid.
// Language is read from ~/.config/tahoe/language ("tr" or "en"); if that file doesn't exist,
// it's auto-detected from the system locale (Qt.locale()) each time, without writing the file,
// so it keeps following the system until the user runs `tahoe-lang en|tr` to pin a choice.
pragma Singleton
import QtQuick
import QtCore

QtObject {
    id: root

    readonly property string configPath: StandardPaths.writableLocation(StandardPaths.ConfigLocation) + "/tahoe/language"

    function readConfig() {
        const xhr = new XMLHttpRequest();
        try {
            xhr.open("GET", root.configPath, false);
            xhr.send(null);
            if (xhr.status === 200 && xhr.responseText) return xhr.responseText.trim();
        } catch (e) { /* file doesn't exist yet: fall through to auto-detect */ }
        return "";
    }

    function detectLang() {
        const saved = root.readConfig();
        if (saved === "en" || saved === "tr") return saved;
        return Qt.locale().name.toLowerCase().indexOf("en") === 0 ? "en" : "tr";
    }

    property string lang: detectLang()

    // Reload lang on demand (call after tahoe-lang changes the config file, e.g. from a D-Bus ping).
    function refresh() { root.lang = root.detectLang(); }

    readonly property var strings: ({
        notifications_title:      { tr: "Bildirimler",                 en: "Notifications" },
        do_not_disturb:           { tr: "Rahatsız Etme",                en: "Do Not Disturb" },
        clear_history:            { tr: "Geçmişi temizle",             en: "Clear history" },
        no_notifications:         { tr: "Bildirim yok",                 en: "No Notifications" },
        job_file_count:           { tr: "%1 / %2 dosya",                en: "%1 / %2 files" },
        job_group_count:          { tr: "%1 / %2 tamamlandı",           en: "%1 / %2 done" },
        job_suspended:            { tr: "Duraklatıldı",                 en: "Paused" },
        time_sec_left:            { tr: "%1 sn kaldı",                  en: "%1 sec left" },
        time_min_left:            { tr: "~%1 dk kaldı",                 en: "~%1 min left" },
        time_hour_min_left:       { tr: "~%1 sa %2 dk kaldı",           en: "~%1 hr %2 min left" },
        ago_now:                  { tr: "şimdi",                       en: "now" },
        ago_min:                  { tr: "%1 dk önce",                   en: "%1 min ago" },

        power_adapter_tooltip:    { tr: "Güç adaptörü",                 en: "Power Adapter" },

        menu_file:                { tr: "Dosya",    en: "File" },
        menu_edit:                { tr: "Düzen",    en: "Edit" },
        menu_view:                { tr: "Görüntü",  en: "View" },
        menu_git:                 { tr: "Git",      en: "Source Control" },
        menu_window:              { tr: "Pencere",  en: "Window" },
        menu_help:                { tr: "Yardım",   en: "Help" },

        finder_about:             { tr: "Finder Hakkında",              en: "About Finder" },
        finder_empty_trash:       { tr: "Çöp Kutusunu Aç…",             en: "Open Trash…" },
        file_new_finder_window:   { tr: "Yeni Finder Penceresi",        en: "New Finder Window" },
        file_documents:           { tr: "Belgeler",                     en: "Documents" },
        file_terminal:            { tr: "Terminal",                     en: "Terminal" },
        edit_clipboard_history:   { tr: "Pano Geçmişi",                 en: "Clipboard History" },
        edit_emoji_symbols:       { tr: "Emoji ve Semboller",           en: "Emoji & Symbols" },
        edit_desktop:             { tr: "Masaüstünü Düzenle",           en: "Edit Desktop" },
        view_show_desktop:        { tr: "Masaüstünü Göster",            en: "Show Desktop" },
        view_show_windows:        { tr: "Pencereleri Göster",           en: "Show Windows" },
        git_home:                 { tr: "Ev",                           en: "Home" },
        file_desktop_folder:      { tr: "Masaüstü",                     en: "Desktop" },
        file_downloads_folder:    { tr: "İndirilenler",                 en: "Downloads" },
        file_trash:               { tr: "Çöp Kutusu",                   en: "Trash" },
        window_all_windows:       { tr: "Tüm Pencereler",                en: "All Windows" },
        help_system_settings:     { tr: "Sistem Ayarları",               en: "System Settings" },
        help_kde_help_center:     { tr: "KDE Yardım Merkezi",            en: "KDE Help Center" },

        apple_about_this_mac:     { tr: "Bu Mac Hakkında",               en: "About This Mac" },
        apple_system_settings:    { tr: "Sistem Ayarları…",              en: "System Settings…" },
        apple_force_quit:         { tr: "Zorla Çık…",                    en: "Force Quit…" },
        apple_restart:            { tr: "Yeniden Başlat…",               en: "Restart…" },
        action_shutdown:          { tr: "Kapat…",                        en: "Shut Down…" },
        apple_lock_screen:        { tr: "Ekranı Kilitle",                en: "Lock Screen" },
        apple_sleep:              { tr: "Uyut",                          en: "Sleep" },
        apple_logout_user:        { tr: "Oturumu Kapat: %1…",            en: "Log Out %1…" },

        wifi_known_networks:      { tr: "Bilinen Ağlar",                 en: "Known Networks" },
        wifi_other_networks:      { tr: "Diğer Ağlar",                   en: "Other Networks" },
        wifi_settings:            { tr: "Wi-Fi Ayarları…",               en: "Wi-Fi Settings…" },
        bluetooth_settings:       { tr: "Bluetooth Ayarları…",           en: "Bluetooth Settings…" },
        wifi_not_connected:       { tr: "Bağlı değil",                   en: "Not Connected" },
        wifi_off:                 { tr: "Kapalı",                        en: "Off" },
        wifi_searching:           { tr: "Ağlar aranıyor…",               en: "Searching for networks…" },
        wifi_disabled:            { tr: "Wi-Fi kapalı",                  en: "Wi-Fi is off" },
        bluetooth_no_device:      { tr: "Aygıt yok",                     en: "No devices" },
        bluetooth_disabled:       { tr: "Bluetooth kapalı",              en: "Bluetooth is off" },
        network_join:             { tr: "Katıl",                         en: "Join" },
        network_connected:        { tr: "Bağlı",                         en: "Connected" },

        media_no_playback:        { tr: "Çalınan Yok",                   en: "Not Playing" },
        focus_label:              { tr: "Odak",                          en: "Focus" },
        dnd_label:                { tr: "Rahatsız Etme",                 en: "Do Not Disturb" },
        appearance_label:         { tr: "Görünüm",                       en: "Appearance" },
        appearance_light:         { tr: "Açık",                          en: "Light" },
        appearance_dark:          { tr: "Koyu",                          en: "Dark" },

        power_source_label:       { tr: "Güç Kaynağı: %1",               en: "Power Source: %1" },
        power_adapter:            { tr: "Güç Adaptörü",                  en: "Power Adapter" },
        battery:                  { tr: "Pil",                           en: "Battery" },
        battery_full:             { tr: "Tamamen şarj oldu",             en: "Fully Charged" },
        battery_waiting_limit:    { tr: "Şarj beklemede (sınır %%1)",    en: "Charging Held (limit %1%)" },
        battery_waiting:          { tr: "Şarj beklemede",                en: "Charging Held" },
        battery_charging:         { tr: "Şarj oluyor",                   en: "Charging" },
        battery_time_to_full:     { tr: "Dolmasına %1",                  en: "%1 Until Full" },
        battery_time_remaining:   { tr: "Kalan süre: %1",                en: "%1 Remaining" },
        battery_settings:         { tr: "Pil Ayarları…",                 en: "Battery Settings…" },
        keyboard_settings:        { tr: "Klavye Ayarlarını Aç…",         en: "Open Keyboard Settings…" },
        keyboard_backlight:       { tr: "Klavye Aydınlatması",           en: "Keyboard Backlight" },
        osd_microphone:           { tr: "Mikrofon",                      en: "Microphone" },
        osd_display:              { tr: "Ekran",                         en: "Display" },
        osd_volume:               { tr: "Ses",                           en: "Volume" },

        energy_mode_section:      { tr: "Enerji Modu",                   en: "Energy Mode" },
        battery_hour_min:         { tr: "%1 sa %2 dk",                   en: "%1 hr %2 min" },
        energy_low_power:         { tr: "Düşük Güç",                     en: "Low Power" },
        energy_automatic:         { tr: "Otomatik",                      en: "Automatic" },
        energy_high_power:        { tr: "Yüksek Güç",                    en: "High Power" },

        weather_today:            { tr: "Bugün",                         en: "Today" },
        weather_wind:             { tr: "Rüzgar",                        en: "Wind" },
        weather_rain:             { tr: "Yağış",                         en: "Rain" },
        weather_humidity:         { tr: "Nem",                           en: "Humidity" },
        weather_7day_forecast:    { tr: "7 GÜNLÜK TAHMİN",               en: "7-DAY FORECAST" },
        weather_open_app:         { tr: "Hava Durumu'nu Aç…",            en: "Open Weather…" },
        date_time_settings:       { tr: "Tarih ve Saat…",                en: "Date & Time…" },

        spotlight_mode_apps:         { tr: "Uygulamalar",               en: "Applications" },
        spotlight_mode_files:        { tr: "Dosyalar",                  en: "Files" },
        spotlight_mode_actions:      { tr: "Eylemler",                  en: "Actions" },
        spotlight_mode_clipboard:    { tr: "Pano",                      en: "Clipboard" },
        spotlight_search_default:    { tr: "Spotlight'ta Ara",          en: "Search Spotlight" },
        spotlight_search_apps:       { tr: "Uygulamalarda Ara",         en: "Search Applications" },
        spotlight_search_files:      { tr: "Dosyalarda Ara",            en: "Search Files" },
        spotlight_search_actions:    { tr: "Eylemlerde Ara",            en: "Search Actions" },
        spotlight_search_clipboard:  { tr: "Pano Geçmişinde Ara",       en: "Search Clipboard History" },
        spotlight_best_match:        { tr: "En İyi Sonuç",              en: "Top Hit" },
        spotlight_no_results:        { tr: "Sonuç Bulunamadı",          en: "No Results Found" },
        spotlight_clipboard_empty:   { tr: "Pano geçmişi boş",          en: "Clipboard history is empty" },

        logout_title_default:     { tr: "Ne yapmak istiyorsunuz?",       en: "What would you like to do?" },
        logout_confirm_reboot:    { tr: "Bilgisayarınızı şimdi yeniden başlatmak istediğinizden emin misiniz?",
                                     en: "Are you sure you want to restart your computer now?" },
        logout_confirm_halt:      { tr: "Bilgisayarınızı şimdi kapatmak istediğinizden emin misiniz?",
                                     en: "Are you sure you want to shut down your computer now?" },
        logout_confirm_logout:    { tr: "Tüm uygulamalardan çıkıp oturumu kapatmak istediğinizden emin misiniz?",
                                     en: "Are you sure you want to close all applications and log out?" },
        logout_hint:              { tr: "Bilgisayarı uyutabilir, yeniden başlatabilir, kapatabilir ya da oturumu kapatabilirsiniz.",
                                     en: "You can put the computer to sleep, restart it, shut it down, or log out." },
        logout_auto_reboot:       { tr: "Hiçbir şey yapmazsanız, bilgisayar %1 saniye içinde otomatik olarak yeniden başlayacak.",
                                     en: "If you do nothing, the computer will restart automatically in %1 seconds." },
        logout_auto_halt:         { tr: "Hiçbir şey yapmazsanız, bilgisayar %1 saniye içinde otomatik olarak kapanacak.",
                                     en: "If you do nothing, the computer will shut down automatically in %1 seconds." },
        logout_auto_logout:       { tr: "Hiçbir şey yapmazsanız, %1 saniye içinde otomatik olarak oturumunuz kapatılacak.",
                                     en: "If you do nothing, you will be logged out automatically in %1 seconds." }
    })

    function tr(key, subs) {
        const entry = root.strings[key];
        if (!entry) return key;
        let s = (root.lang === "en") ? entry.en : entry.tr;
        if (subs) for (let i = 0; i < subs.length; ++i) s = s.replace("%" + (i + 1), subs[i]);
        return s;
    }
}
