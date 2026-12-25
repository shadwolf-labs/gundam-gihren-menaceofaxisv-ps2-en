/* sd0keep.c - SD0 packing that keeps the ORIGINAL packed bytes wherever the content did not change (small release patches:
   the game's own data must not end up in them). Build: gcc -O2 -shared -o tools/sd0keep.dll tools/sd0keep.c
   Equal stretches of old and new content are found with a hash of 16 bytes; there the original codes are repeated one by one, as long as
   what they copy from is the same in the new file. Codes sit in groups of 8 behind one flag byte, so after a changed stretch single
   plain bytes are split off until the codes fall on the same place in their group as in the original: from there the bytes are identical. */
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned int u32;
typedef struct { int pos, len, kind, v; } Tok;             /* kind 0 plain byte, 1 fill, 2 plain run, 3 copy */
static u8 *O; static int on, fp, nt;                       /* output, its length, place of the flag byte, codes so far */
static void code(int one) { if (nt % 8 == 0) { fp = on; O[on++] = 0; } if (one) O[fp] |= 1 << (nt % 8); nt++; }
static void put(const u8 *d, int kind, int len, int v) {
    if (kind == 0) { code(0); O[on++] = d[0]; }
    else if (kind == 1) { code(1); O[on++] = (len - 3) << 4 | 1; O[on++] = d[0]; }
    else if (kind == 2) { int q = len - 18; code(1); O[on++] = (q & 15) << 4 | 2; O[on++] = q >> 4; memcpy(O + on, d, len); on += len; }
    else if (len < 16) { code(1); O[on++] = (v & 15) << 4 | len; O[on++] = v >> 4; }
    else { code(1); O[on++] = (v & 15) << 4; O[on++] = v >> 4; O[on++] = len - 16; }
}
static u32 h16(const u8 *p) { u32 h = 0; for (int i = 0; i < 16; i++) h = h * 16777619u + p[i] + 1; return h ^ h >> 15; }
#define HB 18
static void own(const u8 *d, int a, int b, int *head, int *prev, int *done) {      /* our own codes for d[a:b], lazy */
#define ADD(k) do { if (*done == (k)) { if ((k) + 3 <= b) { u32 h = (d[k] | d[(k)+1] << 8 | d[(k)+2] << 16) * 2654435761u >> 14; prev[k] = head[h]; head[h] = k; } (*done)++; } } while (0)
    int i = a;
    while (i < b) {
        int L[2] = {0, 0}, V[2] = {0, 0};
        for (int z = 0; z < 2 && i + z + 3 <= b; z++) {
            int k = i + z, m = b - k < 271 ? b - k : 271, r = 1; if (z) ADD(i);
            while (r < 18 && r < m && d[k + r] == d[k]) r++;
            if (r >= 3) L[z] = r;
            u32 h = (d[k] | d[k + 1] << 8 | d[k + 2] << 16) * 2654435761u >> 14; int t = 512;
            for (int q = head[h]; q >= 0 && k - q <= 4095 && t--; q = prev[q]) if (q < k) { int l = 0; while (l < m && d[q + l] == d[k + l]) l++; if (l >= 3 && l > L[z]) L[z] = l, V[z] = k - q; if (l == m) break; }
        }
        if (L[0] < 3 || (L[1] > L[0] + 1)) { put(d + i, 0, 1, 0); ADD(i); i++; continue; }
        put(d + i, V[0] ? 3 : 1, L[0], V[0]); for (int k = i; k < i + L[0]; k++) ADD(k); i += L[0];
    }
}
/* old packed file, its content, new content -> packed length (12-byte head left empty); *kept = bytes of content whose original codes were repeated */
int sd0_keep(int MIN, const u8 *pk, const u8 *old, int no, const u8 *d, int n, u8 *out, int *kept) {
    int cap = no + 8, nk = 0, p = 12, o = 0; Tok *T = malloc(sizeof(Tok) * cap); int *at = malloc(4 * (no + 1)); memset(at, 255, 4 * (no + 1));
    while (o < no) { int f = pk[p++]; for (int j = 0; j < 8 && o < no; j++, f >>= 1) {
        Tok t = {o, 1, 0, 0};
        if (!(f & 1)) p++;
        else { int a = pk[p], b = pk[p + 1], c = a & 15, v = a >> 4 | b << 4; p += 2;
            if (c == 2) t.kind = 2, t.len = v + 18, p += t.len; else if (c == 1) t.kind = 1, t.len = (a >> 4) + 3; else { if (!c) c = pk[p++] + 16; t.kind = 3; t.len = c; t.v = v; } }
        at[o] = nk; T[nk++] = t; o += t.len; } }
    int *H = malloc(4 << HB), *P = malloc(4 * (no + 1)); memset(H, 255, 4 << HB);
    for (int i = no - 16; i >= 0; i--) { u32 h = h16(old + i) >> (32 - HB); P[i] = H[h]; H[h] = i; }
    int *head = malloc(4 << 18), *prev = malloc(4 * (n + 1)); memset(head, 255, 4 << 18); int done = 0;
    O = out; on = 12; nt = 0; *kept = 0; int i = 0, gap = 0, diag = 0;
    while (i < n) {                                         /* i = start of a stretch to match; d[gap:i] waits for our own codes */
        int best = 0, bo = -1;
        if (i + 16 <= n) {
            int q = i + diag; if (q >= 0 && q + 16 <= no) { int l = 0; while (i + l < n && q + l < no && d[i + l] == old[q + l]) l++; if (l >= MIN) best = l, bo = q; }
            if (best < MIN) { int t = 64; for (q = H[h16(d + i) >> (32 - HB)]; q >= 0 && t--; q = P[q]) { int l = 0; while (i + l < n && q + l < no && d[i + l] == old[q + l]) l++; if (l > best) best = l, bo = q; } }
        }
        if (best < MIN) { i++; continue; }
        diag = bo - i; int s = i, e = i + best; while (s < e && at[s + diag] < 0) s++;
        if (s >= e || T[at[s + diag]].pos + T[at[s + diag]].len > bo + best) { i = e; continue; }
        own(d, gap, s, head, prev, &done); int k = at[s + diag], c = s;
        while (k < nk && c + T[k].len <= e) {
            Tok t = T[k]; int need = (k - nt) & 7, ok = 1, b = c + t.len;
            if (t.kind == 3) { ok = t.v <= c && t.v > 0; for (int j = 0; ok && j < t.len; j++) ok = d[c + j] == d[c + j - t.v]; }
            if (!ok) own(d, c, b, head, prev, &done);
            else {
                int least = t.kind == 2 ? 18 : 3, x = 0;
                if (need && t.kind) { x = t.len - least < need ? t.len - least : need; if (t.kind != 2 && x < need && t.len - 1 <= need) x = t.len; }
                for (int j = 0; j < x; j++) put(d + c + j, 0, 1, 0);
                if (x < t.len) put(d + c + x, t.kind, t.len - x, t.v);
                if (!need) *kept += t.len;
            }
            for (int j = done; j < b; j++) { if (j + 3 <= n) { u32 h = (d[j] | d[j + 1] << 8 | d[j + 2] << 16) * 2654435761u >> 14; prev[j] = head[h]; head[h] = j; } done = j + 1; }
            c = b; k++;
        }
        gap = c; i = c < e ? e : c; if (i < c) i = c;
    }
    own(d, gap, n, head, prev, &done);
    while (on & 3) out[on++] = 0;
    free(T); free(at); free(H); free(P); free(head); free(prev); return on;
}
