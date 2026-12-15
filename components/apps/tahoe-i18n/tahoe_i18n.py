"""Tahoe runtime language switch (Turkish / English) for the Python-side helper apps.
Mirrors ~/.local/lib/qt6/qml/org/tahoe/i18n/Translations.qml: same config file, same
auto-detect fallback, parallel key names for the strings that live on the Python side.
"""
import os
from pathlib import Path

_CONFIG = Path.home() / '.config/tahoe/language'

_STRINGS = {
    'control_center_window_title': {'tr': 'Denetim Merkezi', 'en': 'Control Center'},
    'spotlight_window_title':      {'tr': 'Spotlight Arama', 'en': 'Spotlight Search'},

    'cat_tools':      {'tr': 'Araçlar',                  'en': 'Utilities'},
    'cat_social':     {'tr': 'Sosyal',                   'en': 'Social'},
    'cat_internet':   {'tr': 'İnternet',                 'en': 'Internet'},
    'cat_productivity': {'tr': 'Verimlilik ve Finans',   'en': 'Productivity & Finance'},
    'cat_photo_video': {'tr': 'Fotoğraf ve Video',       'en': 'Photo & Video'},
    'cat_music':      {'tr': 'Müzik',                    'en': 'Music'},
    'cat_dev':        {'tr': 'Geliştirici Araçları',     'en': 'Developer Tools'},
    'cat_games':      {'tr': 'Oyunlar',                  'en': 'Games'},
    'cat_education':  {'tr': 'Eğitim',                   'en': 'Education'},
    'cat_other':      {'tr': 'Diğer',                    'en': 'Other'},

    'recents':          {'tr': 'Son Kullanılanlar', 'en': 'Recents'},
    'clipboard_history': {'tr': 'Pano Geçmişi',     'en': 'Clipboard History'},

    'action_lock':          {'tr': 'Ekranı Kilitle',          'en': 'Lock Screen'},
    'action_restart':       {'tr': 'Yeniden Başlat…',         'en': 'Restart…'},
    'action_settings':      {'tr': 'Sistem Ayarları',         'en': 'System Settings'},
    'action_screenshot':    {'tr': 'Ekran Görüntüsü Al',      'en': 'Take Screenshot'},
    'action_region':        {'tr': 'Bölge Ekran Görüntüsü',   'en': 'Region Screenshot'},
    'action_home':          {'tr': 'Ana Klasörü Aç',          'en': 'Open Home Folder'},
    'action_desktop':       {'tr': 'Masaüstünü Göster',       'en': 'Show Desktop'},
    'action_overview':      {'tr': 'Genel Bakış',             'en': 'Overview'},
    'action_trash':         {'tr': 'Çöp Kutusunu Boşalt',    'en': 'Empty Trash'},
    'action_monitor':       {'tr': 'Sistem Monitörü',         'en': 'System Monitor'},
    'action_sleep':         {'tr': 'Uyku',                     'en': 'Sleep'},
    'action_shutdown':      {'tr': 'Kapat…',                   'en': 'Shut Down…'},
    'action_logout':        {'tr': 'Oturumu Kapat…',           'en': 'Log Out…'},
    'action_terminal':      {'tr': 'Yeni Terminal Penceresi',  'en': 'New Terminal Window'},

    'action_subtext':       {'tr': 'Eylem',                    'en': 'Action'},
    'actions_category':     {'tr': 'Eylemler',                 'en': 'Actions'},
    'char_count_subtext':   {'tr': '%1 karakter',               'en': '%1 characters'},
}


def _detect_lang():
    try:
        saved = _CONFIG.read_text().strip()
        if saved in ('tr', 'en'):
            return saved
    except OSError:
        pass
    lang_env = os.environ.get('LANG', '') or os.environ.get('LC_ALL', '')
    return 'en' if lang_env.lower().startswith('en') else 'tr'


def tr(key, *args):
    """Translate `key` to the active language; %1/%2/... placeholders are replaced by `args`."""
    entry = _STRINGS.get(key)
    s = entry[_detect_lang()] if entry else key
    for i, a in enumerate(args, 1):
        s = s.replace('%' + str(i), str(a))
    return s
