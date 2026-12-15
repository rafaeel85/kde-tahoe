#!/bin/sh
# Lets org.tahoe.i18n's Translations.qml singleton read ~/.config/tahoe/language via a
# synchronous file:// XMLHttpRequest (Qt 6 blocks local file reads from QML XHR by default).
export QML_XHR_ALLOW_FILE_READ=1
