// SD0 packer, optimal parse. gcc -O2 -shared -o sd0pack.dll sd0pack.c   (see sd0.py for the format)
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
__declspec(dllexport) int sd0_pack(const u8 *d, int n, u8 *out) {
    int *head = malloc(65536 * 4 * 4), *prev = malloc((n + 1) * 4), *cost = malloc((n + 2) * 4), *len = malloc((n + 1) * 4), *arg = malloc((n + 1) * 4);
    short *ml = malloc((n + 1) * 2), *mo = malloc((n + 1) * 2); int i;
    memset(head, 255, 65536 * 4 * 4);
    for (i = 0; i < n; i++) {
        ml[i] = 0; mo[i] = 0; prev[i] = -1;
        if (i + 3 <= n) {
            unsigned h = (d[i] * 0x9E5F1u ^ d[i + 1] * 0x1F35u ^ d[i + 2] * 0x3u) & 0x3FFFF; int q = head[h], m = n - i < 271 ? n - i : 271, best = 0;
            while (q >= 0 && i - q <= 4095) {
                if (!best || d[q + best] == d[i + best]) { int l = 0; while (l < m && d[q + l] == d[i + l]) l++; if (l > best) { best = l; mo[i] = i - q; if (best == m) break; } }
                q = prev[q];
            }
            if (best >= 3) ml[i] = best;
            prev[i] = head[h]; head[h] = i;
        }
    }
    cost[n] = 0;
    // arg: 0 literal, -1 run of one byte, -2 plain run, else distance
    for (i = n - 1; i >= 0; i--) {
        int c = 9 + cost[i + 1], l = 1, a = 0, k, r = 1;
        while (r < 18 && i + r < n && d[i + r] == d[i]) r++;
        for (k = 3; k <= r; k++) if (17 + cost[i + k] < c) c = 17 + cost[i + k], l = k, a = -1;
        for (k = 3; k <= ml[i]; k++) { int w = k < 16 ? 17 : 25; if (w + cost[i + k] < c) c = w + cost[i + k], l = k, a = mo[i]; }
        for (k = 18; k <= 4113 && i + k <= n; k = k < 64 ? k + 1 : k * 2) if (17 + 8 * k + cost[i + k] < c) c = 17 + 8 * k + cost[i + k], l = k, a = -2;
        if (i + 1 < n && arg[i + 1] == -2 && len[i + 1] < 4113 && 8 + cost[i + 1] < c) c = 8 + cost[i + 1], l = len[i + 1] + 1, a = -2;
        cost[i] = c; len[i] = l; arg[i] = a;
    }
    int p = 12, f = 0, b = 8;
    for (i = 0; i < n; i += len[i]) {
        int l = len[i], a = arg[i];
        if (b == 8) { f = p++; out[f] = 0; b = 0; }
        if (a) out[f] |= 1 << b;
        b++;
        if (!a) out[p++] = d[i];
        else if (a == -1) { out[p++] = (l - 3) << 4 | 1; out[p++] = d[i]; }
        else if (a == -2) { int v = l - 18; out[p++] = (v & 15) << 4 | 2; out[p++] = v >> 4; memcpy(out + p, d + i, l); p += l; }
        else if (l < 16) { out[p++] = (a & 15) << 4 | l; out[p++] = a >> 4; }
        else { out[p++] = (a & 15) << 4; out[p++] = a >> 4; out[p++] = l - 16; }
    }
    while (p & 3) out[p++] = 0;
    free(head); free(prev); free(cost); free(len); free(arg); free(ml); free(mo); return p;
}
