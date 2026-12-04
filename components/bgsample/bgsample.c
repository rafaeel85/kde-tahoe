/* tahoe-bgsample X Y W H  -> prints mean luminance (0..1) of that screen area.
 * Uses KWin org.kde.KWin.ScreenShot2.CaptureArea; KWin authorises it via
 * ~/.local/share/applications/local.tahoe.bgsample.desktop
 * (X-KDE-DBUS-Restricted-Interfaces=org.kde.KWin.ScreenShot2). Used by Spotlight
 * to darken its glass over light windows (2026-12-04). */
#include <gio/gio.h>
#include <gio/gunixfdlist.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <math.h>

static double lin(double c) { return c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4); }

int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: %s X Y W H\n", argv[0]); return 2; }
    int x = atoi(argv[1]), y = atoi(argv[2]), w = atoi(argv[3]), h = atoi(argv[4]);
    GError *err = NULL;
    GDBusConnection *bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, &err);
    if (!bus) { fprintf(stderr, "%s\n", err->message); return 1; }
    int p[2];
    if (pipe(p) < 0) return 1;
    GUnixFDList *fds = g_unix_fd_list_new();
    g_unix_fd_list_append(fds, p[1], NULL);
    close(p[1]);
    GVariantBuilder opts; g_variant_builder_init(&opts, G_VARIANT_TYPE("a{sv}"));
    g_variant_builder_add(&opts, "{sv}", "native-resolution", g_variant_new_boolean(FALSE));
    GUnixFDList *outfds = NULL;
    GVariant *r = g_dbus_connection_call_with_unix_fd_list_sync(bus, "org.kde.KWin", "/org/kde/KWin/ScreenShot2",
        "org.kde.KWin.ScreenShot2", "CaptureArea",
        g_variant_new("(iiuua{sv}h)", x, y, (guint)w, (guint)h, &opts, 0),
        G_VARIANT_TYPE("(a{sv})"), G_DBUS_CALL_FLAGS_NONE, 3000, fds, &outfds, NULL, &err);
    if (!r) { fprintf(stderr, "%s\n", err->message); return 1; }
    GVariant *res = g_variant_get_child_value(r, 0);
    guint32 iw = 0, ih = 0, stride = 0, fmt = 0;
    g_variant_lookup(res, "width", "u", &iw);
    g_variant_lookup(res, "height", "u", &ih);
    g_variant_lookup(res, "stride", "u", &stride);
    g_variant_lookup(res, "format", "u", &fmt);
    size_t n = (size_t)stride * ih, got = 0;
    unsigned char *buf = malloc(n ? n : 1);
    while (got < n) { ssize_t k = read(p[0], buf + got, n - got); if (k <= 0) break; got += k; }
    close(p[0]);
    if (got < n || !iw || !ih) { fprintf(stderr, "short read\n"); return 1; }
    /* QImage formats: 4/5/6 = (A)RGB32 (BGRA bytes on LE); 16/17/18 = RGBX/RGBA8888 (RGBA bytes) */
    int rgba = (fmt >= 16 && fmt <= 18);
    double sum = 0; long cnt = 0;
    for (guint32 j = 0; j < ih; j += 2)
        for (guint32 i = 0; i < iw; i += 2) {
            unsigned char *px = buf + (size_t)j * stride + (size_t)i * 4;
            double R = px[rgba ? 0 : 2] / 255.0, G = px[1] / 255.0, B = px[rgba ? 2 : 0] / 255.0;
            double Y = 0.2126 * lin(R) + 0.7152 * lin(G) + 0.0722 * lin(B);
            sum += Y > 0.008856 ? (1.16 * cbrt(Y) - 0.16) : 9.033 * Y;  /* CIE L* / 100 */
            cnt++;
        }
    printf("%.3f\n", cnt ? sum / cnt : 0.0);
    return 0;
}
