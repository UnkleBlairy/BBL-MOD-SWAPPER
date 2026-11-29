/* SPDX-License-Identifier: GPL-3.0-only (the menu's look comes from ports/felucca/web/emu/felucca_teensy.c) */
/* teensy-fm1: the firmware menu on its own (slot 0). No firmware is built in: every mod, Felucca too, is a ROM on
 * the card that the menu copies into the one port slot (src/roms.rs). This is the screen the menu draws on (the FM-1
 * link's spans), the menu's look (copied from ports/felucca/web/emu/felucca_teensy.c: keep the two the same), and
 * empty stand-ins for the firmware calls the runtime makes (none of them run: the menu never boots a firmware). */
#include <stdint.h>
#include <string.h>
#define EXPORT

static uint16_t web_fb[240 * 240];       /* RGB565 as the panel gets it (high byte first) */
static uint32_t web_draws, teensy_px;
static uint8_t dirty_lo[240], dirty_hi[240];
static void mark(uint32_t y, uint32_t x)
{
    if (dirty_lo[y] > dirty_hi[y]) { dirty_lo[y] = dirty_hi[y] = (uint8_t)x; return; }
    if (x < dirty_lo[y]) dirty_lo[y] = (uint8_t)x;
    if (x > dirty_hi[y]) dirty_hi[y] = (uint8_t)x;
}
static void lcd_blit(uint32_t x, uint32_t y, uint32_t w, uint32_t h, const uint16_t *p)
{
    uint32_t i, j;
    for (j = 0; j < h && y + j < 240u; j++)
        for (i = 0; i < w && x + i < 240u; i++)
            if (web_fb[(y + j) * 240u + x + i] != p[j * w + i]) {
                web_fb[(y + j) * 240u + x + i] = p[j * w + i];
                mark(y + j, x + i);
            }
    teensy_px += w * h;
    web_draws++;
}

/* the canvas (as Felucca's gfx.c): a strip drawn off screen, then blitted */
#define CV_MAX (240u * 64u)
static uint16_t cv_px[CV_MAX];
static uint32_t cv_w, cv_h;
static uint16_t swap16(uint16_t c) { return (uint16_t)((c >> 8) | (c << 8)); }
static void cv_begin(uint32_t w, uint32_t h, uint16_t bg)
{
    uint32_t i;
    uint16_t s = swap16(bg);
    if (w * h > CV_MAX)
        h = CV_MAX / w;
    cv_w = w;
    cv_h = h;
    for (i = 0; i < w * h; i++)
        cv_px[i] = s;
}
static void cv_rect(int32_t x, int32_t y, int32_t w, int32_t h, uint16_t c)
{
    int32_t x1 = x + w, y1 = y + h, i;
    uint16_t sc = swap16(c);
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    if (x1 > (int32_t)cv_w) x1 = (int32_t)cv_w;
    if (y1 > (int32_t)cv_h) y1 = (int32_t)cv_h;
    for (; y < y1; y++)
        for (i = x; i < x1; i++)
            cv_px[(uint32_t)y * cv_w + (uint32_t)i] = sc;
}
static void cv_blit(uint32_t x, uint32_t y) { lcd_blit(x, y, cv_w, cv_h, cv_px); }

EXPORT const uint16_t *teensy_fb(void) { return web_fb; }
EXPORT uint32_t teensy_draws(void) { return web_draws; }
EXPORT uint32_t teensy_pixels(void) { return teensy_px; }
EXPORT uint32_t teensy_ui_frames(void) { return 0; }
EXPORT void teensy_redraw(void) { uint32_t y; for (y = 0; y < 240u; y++) { dirty_lo[y] = 0; dirty_hi[y] = 239; } }
static uint32_t span_row;
EXPORT uint32_t teensy_spans(uint8_t *out, uint32_t cap)
{
    uint32_t len = 0, k;
    for (k = 0; k < 240u; k++) {
        uint32_t y = (span_row + k) % 240u, x0, n, i = 0, o;
        const uint16_t *p;
        if (dirty_lo[y] > dirty_hi[y])
            continue;
        x0 = dirty_lo[y];
        n = dirty_hi[y] - x0 + 1u;
        if (len + 3u + n * 3u > cap) {           /* worst case: every pixel a 1-pixel literal */
            span_row = y;
            return len;
        }
        p = web_fb + y * 240u + x0;
        o = len;
        out[o++] = (uint8_t)y; out[o++] = (uint8_t)x0; out[o++] = (uint8_t)n;
        while (i < n) {
            uint32_t r = 1, l;
            while (i + r < n && r < 128u && p[i + r] == p[i]) r++;
            if (r >= 2u) {
                out[o++] = (uint8_t)(0x80u | (r - 1u));
                memcpy(out + o, &p[i], 2); o += 2;
                i += r;
                continue;
            }
            l = 1;
            while (i + l < n && l < 128u && !(i + l + 1u < n && p[i + l] == p[i + l + 1u])) l++;
            out[o++] = (uint8_t)(l - 1u);
            memcpy(out + o, &p[i], 2u * l); o += 2u * l;
            i += l;
        }
        len = o;
        dirty_lo[y] = 1; dirty_hi[y] = 0;
    }
    span_row = 0;
    return len;
}

/* ---- the menu (as Felucca's glue) ---- */
static const struct { char ch; uint8_t w; uint8_t row[7]; } MB7[] = {
    {' ', 4, {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00}},
    {'-', 6, {0x00, 0x00, 0x00, 0x3F, 0x00, 0x00, 0x00}},
    {'.', 2, {0x00, 0x00, 0x00, 0x00, 0x00, 0x03, 0x03}},
    {'0', 6, {0x1E, 0x33, 0x37, 0x3F, 0x3B, 0x33, 0x1E}},
    {'1', 6, {0x0C, 0x1C, 0x0C, 0x0C, 0x0C, 0x0C, 0x1E}},
    {'2', 6, {0x1E, 0x33, 0x03, 0x06, 0x0C, 0x18, 0x3F}},
    {'3', 6, {0x3E, 0x03, 0x03, 0x1E, 0x03, 0x03, 0x3E}},
    {'4', 6, {0x33, 0x33, 0x33, 0x3F, 0x03, 0x03, 0x03}},
    {'5', 6, {0x3F, 0x30, 0x30, 0x3E, 0x03, 0x03, 0x3E}},
    {'6', 6, {0x1E, 0x30, 0x30, 0x3E, 0x33, 0x33, 0x1E}},
    {'7', 6, {0x3F, 0x03, 0x06, 0x0C, 0x0C, 0x0C, 0x0C}},
    {'8', 6, {0x1E, 0x33, 0x33, 0x1E, 0x33, 0x33, 0x1E}},
    {'9', 6, {0x1E, 0x33, 0x33, 0x1F, 0x03, 0x03, 0x1E}},
    {'A', 6, {0x1E, 0x33, 0x33, 0x3F, 0x33, 0x33, 0x33}},
    {'B', 6, {0x3E, 0x33, 0x33, 0x3E, 0x33, 0x33, 0x3E}},
    {'C', 6, {0x1F, 0x30, 0x30, 0x30, 0x30, 0x30, 0x1F}},
    {'D', 6, {0x3E, 0x33, 0x33, 0x33, 0x33, 0x33, 0x3E}},
    {'E', 6, {0x3F, 0x30, 0x30, 0x3E, 0x30, 0x30, 0x3F}},
    {'F', 6, {0x3F, 0x30, 0x30, 0x3E, 0x30, 0x30, 0x30}},
    {'G', 6, {0x1F, 0x30, 0x30, 0x3F, 0x33, 0x33, 0x1F}},
    {'H', 6, {0x33, 0x33, 0x33, 0x3F, 0x33, 0x33, 0x33}},
    {'I', 6, {0x3F, 0x0C, 0x0C, 0x0C, 0x0C, 0x0C, 0x3F}},
    {'J', 6, {0x0F, 0x06, 0x06, 0x06, 0x06, 0x36, 0x1C}},
    {'K', 6, {0x33, 0x36, 0x3C, 0x38, 0x3C, 0x36, 0x33}},
    {'L', 6, {0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x3F}},
    {'M', 7, {0x63, 0x77, 0x7F, 0x6B, 0x63, 0x63, 0x63}},
    {'N', 6, {0x33, 0x3B, 0x3F, 0x3F, 0x3F, 0x37, 0x33}},
    {'O', 6, {0x1E, 0x33, 0x33, 0x33, 0x33, 0x33, 0x1E}},
    {'P', 6, {0x3E, 0x33, 0x33, 0x3E, 0x30, 0x30, 0x30}},
    {'Q', 6, {0x1E, 0x33, 0x33, 0x33, 0x3F, 0x36, 0x1F}},
    {'R', 6, {0x3E, 0x33, 0x33, 0x3E, 0x3C, 0x36, 0x33}},
    {'S', 6, {0x1F, 0x30, 0x30, 0x1E, 0x03, 0x03, 0x3E}},
    {'T', 6, {0x3F, 0x3F, 0x0C, 0x0C, 0x0C, 0x0C, 0x0C}},
    {'U', 6, {0x33, 0x33, 0x33, 0x33, 0x33, 0x33, 0x1E}},
    {'V', 6, {0x33, 0x33, 0x33, 0x33, 0x33, 0x1E, 0x0C}},
    {'W', 7, {0x63, 0x63, 0x63, 0x6B, 0x7F, 0x77, 0x63}},
    {'X', 6, {0x33, 0x33, 0x1E, 0x0C, 0x1E, 0x33, 0x33}},
    {'Y', 6, {0x33, 0x33, 0x1E, 0x0C, 0x0C, 0x0C, 0x0C}},
    {'Z', 6, {0x3F, 0x03, 0x06, 0x0C, 0x18, 0x30, 0x3F}},
    {'%', 6, {0x31, 0x32, 0x04, 0x08, 0x10, 0x13, 0x23}}, /* teensy-fm1: ROM copy progress */
    /* teensy-fm1: the Sample Lab's symbols (src/lab.rs glyph), for the menu's bottom bar */
    {'\x01', 6, {0x20, 0x38, 0x3E, 0x3F, 0x3E, 0x38, 0x20}}, /* play (start) */
    {'\x02', 7, {0x1C, 0x1C, 0x7F, 0x3E, 0x1C, 0x08, 0x7F}}, /* download (start) */
    {'\x04', 6, {0x0C, 0x1E, 0x3F, 0x0C, 0x0C, 0x0C, 0x0C}}, /* up */
    {'\x05', 6, {0x0C, 0x0C, 0x0C, 0x0C, 0x3F, 0x1E, 0x0C}}, /* down */
};
static uint32_t mb_w(const char *t, uint32_t sx, uint32_t gap)
{
    uint32_t w = 0, i;
    for (; *t; t++)
        for (i = 0; i < sizeof MB7 / sizeof MB7[0]; i++)
            if (MB7[i].ch == (*t >= 'a' && *t <= 'z' ? *t - 32 : *t))
                w += MB7[i].w * sx + (t[1] ? gap : 0u);
    return w;
}
static void mb_text(int32_t x, int32_t y, const char *t, uint32_t sx, uint32_t sy, uint32_t gap, uint16_t c)
{
    uint32_t i, r, k, n;
    for (; *t; t++)
        for (i = 0; i < sizeof MB7 / sizeof MB7[0]; i++)
            if (MB7[i].ch == (*t >= 'a' && *t <= 'z' ? *t - 32 : *t)) {
                n = MB7[i].w;
                for (r = 0; r < 7u; r++)
                    for (k = 0; k < n; k++)
                        if (MB7[i].row[r] & (1u << (n - 1u - k)))
                            cv_rect(x + (int32_t)(k * sx), y + (int32_t)(r * sy), (int32_t)sx, (int32_t)sy, c);
                x += (int32_t)(n * sx + gap);
            }
}
/* teensy-fm1: the firmware menu, drawn as the Sample Lab (src/lab.rs layout): a pink banner with the title in black,
 * four big rows (the selected one on pink, the others bare), a scroll bar, a white bottom banner with the controls in
 * black. hint: "left\tright" (the controls at both ends) or one centred line. */
#define MN_ROW_Y 48u
#define MN_ROW_P 42u
#define MN_ROWS 4u
static const uint16_t M_BG = 0x0841, M_INK = 0xFFDF, M_DIM = 0x8C71, M_BOX = 0x2945, M_PINK = 0xF8B2;
static void mn_top(const char *title)
{
    cv_begin(240, MN_ROW_Y, M_BG);
    cv_rect(0, 0, 240, 42, M_PINK);
    mb_text(8, 6, title, 2, 4, 2, M_BG);
    cv_blit(0, 0);
}
static void mn_bottom(const char *hint)
{
    char l[48];
    const char *tab = hint;
    uint32_t m;
    cv_begin(240, 240u - 212u, M_BG);
    cv_rect(0, 1, 240, 27, M_INK);
    while (*tab && *tab != '\t')
        tab++;
    m = (uint32_t)(tab - hint) < sizeof l - 1u ? (uint32_t)(tab - hint) : sizeof l - 1u;
    memcpy(l, hint, m);
    l[m] = 0;
    if (*tab) {
        mb_text(8, 5, l, 2, 3, 2, M_BG);
        mb_text((int32_t)(232u - mb_w(tab + 1, 2, 2)), 5, tab + 1, 2, 3, 2, M_BG);
    } else {
        uint32_t sx = mb_w(l, 2, 2) <= 224u ? 2u : 1u;
        mb_text((int32_t)(240u - mb_w(l, sx, sx)) / 2, 5, l, sx, 3, sx, M_BG);
    }
    cv_blit(0, 212);
}
/* one row strip (y0 .. y0 + MN_ROW_P): a name (moved left by off: the selected long name scrolls), and on the right the
 * details ("version\nstatus", small; the menu passes none now: names only) */
#define MN_TXT_X 16
#define MN_TXT_R 218                                /* a name shows between MN_TXT_X and this; past it, it is cut */
static void mn_row_at(uint32_t r, const char *name, const char *detail, int on, int big_detail, uint32_t off)
{
    uint16_t ink = on ? M_BG : M_INK, dim = on ? M_BG : M_DIM, bar = on ? M_PINK : M_BG;
    cv_begin(240, MN_ROW_P, M_BG);
    if (on)
        cv_rect(8, 0, 218, (int32_t)MN_ROW_P - 4, M_PINK);
    if (name) {
        mb_text(MN_TXT_X - (int32_t)off, 5, name, 2, 4, 2, ink);
        cv_rect(0, 0, 8, (int32_t)MN_ROW_P, M_BG);  /* the name cut at both ends, the bar's edges kept */
        cv_rect(8, 0, MN_TXT_X - 8, (int32_t)MN_ROW_P - 4, bar);
        cv_rect(MN_TXT_R, 0, 226 - MN_TXT_R, (int32_t)MN_ROW_P - 4, bar);
        cv_rect(226, 0, 14, (int32_t)MN_ROW_P, M_BG);
    }
    if (detail && big_detail)
        mb_text(16, 5, detail, 2, 4, 2, ink);
    else if (detail) {
        const char *nl = detail;
        while (*nl && *nl != '\n')
            nl++;
        if (*nl) {
            char top[24];
            uint32_t m = (uint32_t)(nl - detail);
            if (m > sizeof top - 1u)
                m = sizeof top - 1u;
            memcpy(top, detail, m);
            top[m] = 0;
            mb_text((int32_t)(220u - mb_w(top, 1, 1)), 6, top, 1, 2, 1, dim);
            mb_text((int32_t)(220u - mb_w(nl + 1, 1, 1)), 22, nl + 1, 1, 2, 1, dim);
        } else
            mb_text((int32_t)(220u - mb_w(detail, 1, 1)), 14, detail, 1, 2, 1, dim);
    }
    cv_blit(0, MN_ROW_Y + r * MN_ROW_P);
}
static void mn_row(uint32_t r, const char *name, const char *detail, int on, int big_detail)
{
    mn_row_at(r, name, detail, on, big_detail, 0);
}
/* the selected name, when too long for its row, scrolls (teensy_menu_tick): a pause, slide to its end, a pause, back */
static char mn_sel[40];
static uint32_t mn_sel_row = ~0u, mn_sel_w, mn_sel_t0, mn_sel_off, mn_sel_new;
EXPORT void teensy_menu_tick(uint32_t ms)
{
    const uint32_t room = MN_TXT_R - MN_TXT_X, hold = 1200u, px_ms = 25u;
    uint32_t over, run, t, off;
    if (mn_sel_row >= MN_ROWS || mn_sel_w <= room)
        return;
    if (mn_sel_new) {
        mn_sel_new = 0;
        mn_sel_t0 = ms;
    }
    over = mn_sel_w - room + 4u;
    run = hold + over * px_ms + hold;
    t = (ms - mn_sel_t0) % run;
    off = t < hold ? 0u : t < hold + over * px_ms ? (t - hold) / px_ms : over;
    if (off == mn_sel_off)
        return;
    mn_sel_off = off;
    mn_row_at(mn_sel_row, mn_sel, 0, 1, 0, off);
}
EXPORT void teensy_menu(const char *title, const char *const *names, const char *const *details, uint32_t n,
                        uint32_t sel, const char *hint)
{
    uint32_t i, top = sel >= MN_ROWS / 2u ? sel - MN_ROWS / 2u : 0u;
    if (n > MN_ROWS && top > n - MN_ROWS)
        top = n - MN_ROWS;
    if (n <= MN_ROWS)
        top = 0;
    mn_top(title);
    for (i = 0; i < MN_ROWS; i++) {
        uint32_t k = top + i;
        mn_row(i, k < n ? names[k] : 0, k < n && details ? details[k] : 0, k == sel, 0);
        if (k == sel && k < n) {                    /* the selected one, for the scrolling */
            uint32_t m = 0;
            while (m < sizeof mn_sel - 1u && names[k][m]) { mn_sel[m] = names[k][m]; m++; }
            mn_sel[m] = 0;
            mn_sel_row = i;
            mn_sel_w = mb_w(mn_sel, 2, 2);
            mn_sel_off = 0;
            mn_sel_new = 1;
        }
    }
    /* the scroll bar, over the rows' right edge (as the Lab's) */
    if (n > MN_ROWS) {
        uint32_t h0 = MN_ROWS * MN_ROW_P - 4u, h = h0 * MN_ROWS / n;
        if (h < 8u)
            h = 8u;
        cv_begin(4, h0, M_BOX);
        cv_rect(0, (int32_t)((h0 - h) * top / (n - MN_ROWS)), 4, (int32_t)h, M_PINK);
        cv_blit(230, MN_ROW_Y);
    }
    mn_bottom(hint);
}
/* teensy-fm1: a ROM being copied: the title, its name on pink, under it the progress at the same size (the pink
 * filling as it goes, as the Lab's send), the hint at the bottom */
EXPORT void teensy_loading(const char *title, const char *name, const char *status, uint32_t pct, const char *hint)
{
    uint32_t r;
    mn_top(title);
    mn_row(0, name, 0, 1, 0);
    cv_begin(240, MN_ROW_P, M_BG);
    cv_rect(8, 0, 218, (int32_t)MN_ROW_P - 4, M_BOX);
    cv_rect(8, 0, (int32_t)(218u * (pct > 100u ? 100u : pct) / 100u), (int32_t)MN_ROW_P - 4, M_PINK);
    mb_text(16, 5, status, 2, 4, 2, M_INK);
    cv_blit(0, MN_ROW_Y + MN_ROW_P);
    for (r = 2; r < MN_ROWS; r++)
        mn_row(r, 0, 0, 0, 0);
    cv_begin(240, 4, M_BG);
    cv_blit(0, MN_ROW_Y + MN_ROWS * MN_ROW_P);   /* (the strip under the rows, above the bottom banner) */
    mn_bottom(hint);
}

/* no firmware here: what the runtime would call on one */
static float out_l[1024], out_r[1024];
EXPORT float *web_out_l(void) { return out_l; }
EXPORT float *web_out_r(void) { return out_r; }
EXPORT void web_render(uint32_t n) { (void)n; }
EXPORT void web_boot(void) {}
EXPORT void web_nor_erase(void) {}
EXPORT void web_buttons(uint32_t labels) { (void)labels; }
EXPORT void web_keys(uint32_t mask) { (void)mask; }
EXPORT void web_enc(uint32_t role, int32_t n) { (void)role; (void)n; }
EXPORT void web_master(uint32_t v) { (void)v; }
EXPORT void teensy_raw_input(uint32_t notes, uint32_t buttons) { (void)notes; (void)buttons; }
EXPORT void teensy_raw_enc(uint32_t hw, int32_t n) { (void)hw; (void)n; }
EXPORT void teensy_raw_adc(uint32_t master, uint32_t batt) { (void)master; (void)batt; }
EXPORT uint32_t teensy_leds(uint8_t *out) { (void)out; return 0; }
EXPORT uint32_t teensy_trec_info(uint8_t *o, uint32_t cap) { (void)o; (void)cap; return 0; }
