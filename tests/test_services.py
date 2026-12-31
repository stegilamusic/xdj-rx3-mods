# SPDX-License-Identifier: MPL-2.0
"""The shared input, audio and image services, against fake native hooks."""
import re
import unittest

from tests import test_framework

# A hook table standing in for the firmware: installing records the
# replacement and hands back an "original" the test can observe.
HOOKS = r'''
struct installed_hook;
static void *replacement[8];
static unsigned long address_of[8];
static unsigned installed, detached, released, refuse_address, refuse_detach;
static void *original_for(unsigned long address);
static void *fake_install(struct installed_hook *h, unsigned long a, const uint8_t g[8], void *r,void **o) {
    (void)h; assert(g);
    if (a == refuse_address) return 0;
    replacement[installed] = r; address_of[installed++] = a;
    if (o) *o = original_for(a); /* published before the detour, like the service */
    return original_for(a);
}
void *install_hook(struct installed_hook *h, unsigned long a, const uint8_t g[8], void *r,void **o) { return fake_install(h, a, g, r, o); }
void *install_pc_ldr_hook(struct installed_hook *h, unsigned long a, const uint8_t g[8], void *r,void **o) { return fake_install(h, a, g, r, o); }
int detach_hook(struct installed_hook *h) { (void)h; detached++; return !refuse_detach; }
int release_hook(struct installed_hook *h) { (void)h; released++; return 1; }
int uninstall_hook(struct installed_hook *h) { (void)h; return 1; }
static void *hooked(unsigned long address) {
    for (unsigned i = installed; i > 0; i--) if (address_of[i - 1] == address) return replacement[i - 1];
    return 0;
}
'''


def images_unit():
    """The image service, with the player's code it looks at in an array."""
    source = (test_framework.MODULES / 'core/services/rx3_images.c').read_text(encoding='utf-8')
    for number, name in enumerate(('SURFACE', 'COLOUR', 'DRAW')):
        source, found = re.subn(rf'#define HW_FILL_{name}_CODE \(\(unsigned long\)0x[0-9a-f]+\)',
                                f'#define HW_FILL_{name}_CODE (&fill_code[{number}])', source)
        assert found == 1, name
    source, found = re.subn(r'#define FILL_REGISTER \(\(unsigned long\)0x[0-9a-f]+\)',
                            '#define FILL_REGISTER (&colour_register)', source)
    assert found == 1
    return 'static unsigned colour_register;\nstatic uint32_t fill_code[3] = {0xe590401cu, 0xe594c054u, 0xe594c094u};\n' + source


# Its own includes are relative to where it lives.
IMAGES_FLAGS = ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function',
                '-I', str(test_framework.MODULES / 'core/services')]


class ServiceTests(unittest.TestCase):
    run_units = test_framework.FrameworkTests.run_units

    def test_pad_chain_priority_consumption_and_last_client_removal(self):
        self.run_units(HOOKS + r'''
#include "core/api/rx3_input_api.h"
#include "core/services/rx3_input.h"
static unsigned player_calls, first_calls, second_calls, first_takes, keys_seen;
static int player_pad(void *p, const void *e) { (void)p; (void)e; player_calls++; return 7; }
static int player_key(void *t, unsigned k, unsigned o, unsigned c, unsigned a, unsigned b, unsigned d) {
    (void)t; (void)k; (void)o; (void)c; (void)a; (void)b; (void)d; return 9;
}
static void *original_for(unsigned long a) {
    return a == 0x003060e8u ? (void *)player_pad : (void *)player_key;
}
static struct rx3_pad_event last;
static int first(const struct rx3_pad_event *e) { first_calls++; last = *e; return first_takes; }
static int second(const struct rx3_pad_event *e) { (void)e; second_calls++; return 0; }
static int watch(const struct rx3_key_event *e) { keys_seen += e->key == RX3_KEY_SHIFT; return e->key == 0x0210u; }
static const char a = 0, b = 0;
int main(void) {
    /* Registration order does not decide dispatch order; priority does. */
    assert(rx3_input_owned.register_pad(&b, 20, second));
    assert(rx3_input_owned.register_pad(&a, 10, first));
    assert(!rx3_input_owned.register_pad(&a, 10, first));
    assert(installed == 1);
    int (*pad)(void *, const void *) = hooked(0x003060e8u);
    uint8_t player[0x80] = {0}; player[0x26] = 2; player[0x74] = 2;
    uint8_t event[12] = {0}; event[8] = 0x1b; event[9] = 0x41; event[10] = 0; event[11] = 3;
    assert(pad(player, event) == 7 && first_calls == 1 && second_calls == 1 && player_calls == 1);
    /* The channel names the deck; without one the dispatching player does. */
    assert(last.code == 0x411b && last.operation == 3 && last.deck == 1 && last.pad_mode == 2);
    /* Each pad mode has a flag of its own for its second page. */
    assert(!last.pad_page);
    player[0x7a] = 1; pad(player, event); assert(!last.pad_page);
    player[0x7b] = 1; pad(player, event); assert(last.pad_page);
    player[0x7b] = 0; first_calls = second_calls = player_calls = 1;
    event[10] = 1; pad(player, event); assert(last.deck == 0 && last.channel == 1);
    /* A consumed event goes no further, and the player never sees it. */
    first_takes = 1; player_calls = 0;
    assert(pad(player, event) == 1 && second_calls == 2 && !player_calls);
    /* Removing one client keeps the shared hook for the other. */
    rx3_input_owned.unregister_owner(&a);
    assert(!detached); pad(player, event); assert(second_calls == 3 && player_calls == 1);
    rx3_input_owned.unregister_owner(&b);
    assert(detached == 1 && released == 1);
    /* SHIFT is tracked before handlers run; a consumed key returns 0. */
    assert(rx3_input_owned.register_key(&a, 10, watch));
    int (*key)(void *, unsigned, unsigned, unsigned, unsigned, unsigned, unsigned) = hooked(0x0037ad64u);
    assert(key(0, RX3_KEY_SHIFT, 0, 2, 0, 0, 0) == 9 && keys_seen == 1);
    assert(rx3_input.shift_held(2) && rx3_input.shift_held(RX3_NO_DECK) && !rx3_input.shift_held(1));
    assert(key(0, 0x0210u, 0, 0, 0, 0, 0) == 0);
    assert(key(0, RX3_KEY_SHIFT, 3, 2, 0, 0, 0) == 9 && !rx3_input.shift_held(RX3_NO_DECK));
    /* A refused restore keeps the trampoline and passes everything through. */
    refuse_detach = 1; rx3_input_owned.unregister_owner(&a);
    assert(key(0, 0x0210u, 0, 0, 0, 0, 0) == 9);
    return 0;
}
''', ['core/services/rx3_input.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_a_pad_mode_key_can_be_answered_by_modules(self):
        self.run_units(HOOKS + r'''
#include "core/services/rx3_input.h"
static unsigned calls, native_calls, closes, answer, keys;
static struct rx3_mode_event seen;
static int native(void *p, const void *e) { (void)p; (void)e; native_calls++; return 7; }
static int player_key(void *t, unsigned k, unsigned o, unsigned c, unsigned x, unsigned y, unsigned z) {
    (void)t; (void)k; (void)o; (void)c; (void)x; (void)y; (void)z; return 9;
}
static void *original_for(unsigned long a) { return a == 0x00306b78u ? (void *)native : (void *)player_key; }
static unsigned answers(const struct rx3_mode_event *e) { calls++; seen = *e; return answer; }
static unsigned other_calls, other_answer;
static unsigned others(const struct rx3_mode_event *e) { (void)e; other_calls++; return other_answer; }
static void close_panel(void) { closes++; }
static int watch(const struct rx3_key_event *e) { (void)e; keys++; return 0; }
static const char a = 0, b = 0, c = 0;
int main(void) {
    rx3_input_bind_mode_keys(close_panel);
    assert(rx3_input_owned.claim_mode_keys(&b));
    assert(rx3_input_owned.register_mode(&a, answers) && !rx3_input_owned.register_mode(&a, others));
    int (*mode)(void *, const void *) = hooked(0x00306b78u);
    int (*key)(void *, unsigned, unsigned, unsigned, unsigned, unsigned, unsigned) = hooked(0x0037ad64u);
    uint8_t player[0x80] = {0}, event[12] = {0};
    player[0x26] = 2; player[0x74] = 2; player[0x7b] = 1;
    event[8] = 0x15; event[9] = 0x41;
    /* The deck is the player's when no channel names it, and SHIFT is that deck's own. */
    key(0, RX3_KEY_SHIFT, 0, 1, 0, 0, 0);
    assert(mode(player, event) == 7 && calls == 1 && closes == 1 && native_calls == 1);
    assert(seen.mode == 2 && seen.deck == 1 && !seen.shift && seen.pad_mode == 2 && seen.pad_page == 1);
    event[10] = 1; assert(mode(player, event) == 7 && !seen.deck && seen.shift);
    key(0, RX3_KEY_SHIFT, 3, 1, 0, 0, 0);
    assert(mode(player, event) == 7 && !seen.shift && calls == 3 && closes == 3);
    /* Each answer on its own. */
    answer = RX3_MODE_TAKEN; assert(mode(player, event) == 1 && native_calls == 3 && closes == 4);
    answer = RX3_MODE_KEEP_PANEL; assert(mode(player, event) == 7 && native_calls == 4 && closes == 4);
    /* A second module sees the same presses, and what either answers holds. */
    assert(rx3_input_owned.register_mode(&c, others));
    calls = 0; other_answer = RX3_MODE_TAKEN;
    assert(mode(player, event) == 1 && calls == 1 && other_calls == 1 && native_calls == 4 && closes == 4);
    answer = 0; other_answer = 0; assert(mode(player, event) == 7 && native_calls == 5 && closes == 5);
    rx3_input_owned.unregister_owner(&c); assert(!detached); closes = 4;
    assert(mode(player, event) == 7 && other_calls == 2 && closes == 5); closes = 4;
    /* A release, and any other key, are the player's. */
    answer = RX3_MODE_TAKEN | RX3_MODE_KEEP_PANEL; calls = 0;
    event[11] = 2; assert(mode(player, event) == 7);
    event[11] = 0; event[8] = 0x17; assert(mode(player, event) == 7 && !calls);
    /* Each hook stays for whoever else is on it. */
    assert(rx3_input_owned.register_key(&b, 10, watch));
    rx3_input_owned.unregister_owner(&a); assert(!detached);
    event[8] = 0x15; assert(mode(player, event) == 7 && !calls && closes == 5);
    assert(rx3_input_owned.register_mode(&a, answers));
    rx3_input_owned.unregister_owner(&b); assert(!detached);
    assert(mode(player, event) == 1 && calls == 1);
    rx3_input_owned.unregister_owner(&a); assert(detached == 2);
    return 0;
}
''', ['core/services/rx3_input.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function'])

    def test_declared_lights_reach_only_the_leds_they_name(self):
        self.run_units(HOOKS + r"""
#include "core/services/rx3_input.c"
static void native_refresh(void *a, void *b) { (void)a; (void)b; }
static void *original_for(unsigned long a) { (void)a; return (void *)native_refresh; }
struct write { uint8_t *led; int state, flag; unsigned period, origin; uint32_t rgb; };
static struct write writes[64];
static unsigned count;
static void fake_state(void *led, int state, unsigned period, unsigned origin, long x, int y) {
    (void)x; (void)y; writes[count++] = (struct write){led, state, -1, period, origin, 0};
}
static void fake_colour(void *led, int state, int dim, const void *rgb) {
    const uint8_t *c = rgb;
    writes[count++] = (struct write){led, state, dim, 0, 0, (uint32_t)c[0] << 16 | c[1] << 8 | c[2]};
}
static void fake_force(void *led, int state, unsigned period, unsigned origin, long x, int dim) {
    (void)x; writes[count++] = (struct write){led, state + 10, dim, period, origin, 0};
}
static void fake_forced_colour(void *led, int state, int dim, const void *rgb) {
    fake_colour(led, state + 10, dim, rgb);
}
static void jump(unsigned deck, unsigned control, struct rx3_light *light) {
    assert(!deck);
    if (control == 0) { light->state = RX3_LIGHT_ON; light->rgb = 0xffffff; }
    if (control == 7) { light->state = RX3_LIGHT_DIM; light->rgb = 0; }
}
static void mixer(unsigned deck, unsigned control, struct rx3_light *light) {
    assert(deck == RX3_NO_DECK);
    if (control == RX3_LIGHT_COLOR_FX_SPACE) light->state = RX3_LIGHT_ON;
    if (control == RX3_LIGHT_COLOR_FX_DUB_ECHO) light->state = RX3_LIGHT_OFF;
    if (control == RX3_LIGHT_COLOR_FX_SWEEP) light->state = RX3_LIGHT_BLINK;
}
static unsigned asked;
static void slip(unsigned deck, unsigned control, struct rx3_light *light) {
    asked++; assert(deck == 1);
    if (control == 5) { light->state = RX3_LIGHT_BLINK; light->rgb = 0x00ff00; }
    if (control == 6) { light->state = RX3_LIGHT_DIM; light->rgb = 0x0000ff; }
}
static void pads(unsigned deck, unsigned control, struct rx3_light *light) {
    (void)deck;
    if (control == RX3_LIGHT_SHIFT) { light->state = RX3_LIGHT_ON; light->rgb = 0xff0000; }
    if (control == 0) { light->state = RX3_LIGHT_DIM; light->rgb = 0x123456; }
}
static uint8_t entries[6][44];
static void set_led(unsigned i, unsigned id, unsigned channel) {
    memcpy(entries[i], &id, 4); memcpy(entries[i] + 4, &channel, 4);
}
static const char owner = 0, other = 0;
int main(void) {
    led_state_writer = fake_state; led_colour_writer = fake_colour; led_force_writer = fake_force;
    led_force_colour_writer = fake_forced_colour;
    assert(rx3_input_owned.register_lights(&owner, RX3_LIGHTS_SLIP_LOOP, slip));
    assert(!rx3_input_owned.register_lights(&owner, RX3_LIGHTS_SLIP_LOOP, slip));
    assert(rx3_input_owned.register_lights(&owner, RX3_LIGHTS_PADS, pads));
    uint8_t list[16] = {0}; uint8_t *base = &entries[0][0]; uint16_t n = 6;
    memcpy(list + 4, &n, 2); memcpy(list + 8, &base, sizeof(base));
    /* SLIP LOOP, deck 2: only its own pads 1 to 8 (IDs 18 to 25) are asked. */
    set_led(0, 23, 2); set_led(1, 24, 2); set_led(2, 23, 1); set_led(3, 14, 2);
    set_led(4, 17, 2); set_led(5, 25, 2);
    uint8_t player[0x40] = {0}; player[0x26] = 2;
    void (*slip_refresh)(void *, void *) = hooked(0x002fcc04u);
    slip_refresh(player, list);
    assert(asked == 3);
    /* Blink carries the half-period and the shared origin; a steady light in
       this refresh changes only the colour. */
    assert(count == 3);
    assert(writes[0].led == entries[0] && writes[0].state == 2 && writes[0].period == 500);
    assert(writes[1].led == entries[0] && writes[1].rgb == 0x00ff00);
    assert(writes[2].led == entries[1] && writes[2].state == 1 && writes[2].flag == 1 && writes[2].rgb == 0x0000ff);
    unsigned origin = writes[0].origin;
    assert(rx3_input.blink_on());
    slip_refresh(player, list); assert(writes[3].origin == origin);
    rx3_input.blink_restart(); (void)rx3_input.blink_on();
    /* The unit-wide refresh: pads at 1 to 8 here, SHIFT at 14, states set. */
    count = 0; set_led(0, 1, 1); set_led(1, 2, 1); set_led(2, 14, 0);
    set_led(3, 30, 1); set_led(4, 9, 1); set_led(5, 0, 1);
    void (*pad_refresh)(void *, void *) = hooked(0x002f6318u);
    pad_refresh(0, list);
    assert(count == 4);
    assert(writes[0].led == entries[0] && writes[0].state == 1 && writes[1].flag == 1 && writes[1].rgb == 0x123456);
    assert(writes[2].led == entries[2] && writes[3].flag == 0 && writes[3].rgb == 0xff0000);
    /* The mixer refresh forces the COLOR FX LEDs it is answered for: SPACE 46,
       DUB ECHO 43, SWEEP 42; FILTER (41) left native, 99 is not a COLOR FX. */
    assert(rx3_input_owned.register_lights(&owner, RX3_LIGHTS_MIXER, mixer));
    assert(!rx3_input_owned.register_lights(&owner, RX3_LIGHTS_MIXER, mixer));
    count = 0; set_led(0, 46, 0); set_led(1, 43, 0); set_led(2, 42, 0);
    set_led(3, 41, 0); set_led(4, 99, 0); set_led(5, 44, 0);
    void (*mixer_refresh)(void *, void *) = hooked(0x002d0874u);
    mixer_refresh(0, list);
    assert(count == 3);
    assert(writes[0].led == entries[0] && writes[0].state == 11 && writes[0].flag == 0);
    assert(writes[1].led == entries[1] && writes[1].state == 10);
    assert(writes[2].led == entries[2] && writes[2].state == 12 && writes[2].period == 500);
    /* BEAT JUMP turns off the pads with nowhere to jump: state and colour of a
       steady light are forced in one go. The pads nobody answers for stay its own. */
    assert(rx3_input_owned.register_lights(&other, RX3_LIGHTS_BEAT_JUMP, jump));
    assert(!rx3_input_owned.register_lights(&other, RX3_LIGHTS_COUNT, jump));
    count = 0; set_led(0, 18, 1); set_led(1, 25, 1); set_led(2, 20, 1);
    set_led(3, 18, 2); set_led(4, 14, 1); set_led(5, 26, 1);
    player[0x26] = 1;
    void (*jump_refresh)(void *, void *) = hooked(0x002fe544u);
    jump_refresh(player, list);
    assert(count == 2 && writes[0].led == entries[0] && writes[0].state == 11 && !writes[0].flag && writes[0].rgb == 0xffffff);
    assert(writes[1].led == entries[1] && writes[1].state == 11 && writes[1].flag == 1 && !writes[1].rgb);
    /* An owner gone, its native refreshes are handed back; the others' stay. */
    rx3_input_owned.unregister_owner(&owner);
    assert(detached == 3 && released == 3);
    rx3_input_owned.unregister_owner(&other);
    assert(detached == 4 && released == 4);
    return 0;
}
""", [], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_memory_ledger_counts_what_others_have_in_flight(self):
        self.run_units(r"""
static const char *meminfo = "MemTotal: 1000000 kB\nMemAvailable:     10000 kB\n";
static int fake_open(const char *path, int flags, ...) { (void)flags; assert(!strcmp(path, "/proc/meminfo")); return 5; }
static ssize_t fake_read(int fd, void *out, size_t n) { assert(fd == 5); size_t l = strlen(meminfo); if (l > n) l = n; memcpy(out, meminfo, l); return (ssize_t)l; }
static int fake_close(int fd) { assert(fd == 5); return 0; }
#define open fake_open
#define read fake_read
#define close fake_close
#include "core/services/rx3_memory.c"
static const char stems = 0, samples = 0, theme = 0;
int main(void) {
    const struct rx3_memory_service *m = &rx3_memory;
    assert(m->available_kb() == 10000);
    /* The floor is the caller's: 6000 KiB reserved, 4000 KiB to give. */
    assert(!m->reserve(&stems, 4001u * 1024u, 6000));
    assert(m->reserve(&stems, 4000u * 1024u, 6000));
    /* Until it is resident, what one owner reserved is not there for another. */
    assert(!m->reserve(&theme, 1024u, 6000));
    m->settle(&stems, 4000u * 1024u);
    assert(m->held() == 4000u * 1024u);
    /* Settled pages are in the kernel's own figure now; /proc answers. */
    assert(m->reserve(&theme, 1024u, 6000));
    m->abandon(&theme, 1024u);
    assert(m->reserve(&theme, 4000u * 1024u, 6000));
    m->abandon(&theme, 4000u * 1024u);
    /* A zero floor records and never refuses. */
    assert(m->reserve(&samples, 1u << 30, 0));
    m->settle(&samples, 1u << 30);
    m->release(&samples, 1u << 30);
    m->release(&stems, 4000u * 1024u);
    assert(m->held() == 0);
    /* Unreadable memory refuses anything with a floor. */
    meminfo = "";
    assert(!m->reserve(&stems, 1024u, 1) && m->reserve(&stems, 1024u, 0));
    return 0;
}
""", [], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function'])

    def test_loader_runs_in_order_and_release_waits_for_the_running_job(self):
        self.run_units(r"""
#include "core/services/rx3_loader.h"
static const char stems = 0, samples = 0;
static volatile int order[8], ran, discarded, gate, saw_stopping;
static void record(void *c) { order[ran++] = (int)(intptr_t)c; }
static void blocking(void *c) {
    (void)c; order[ran++] = 99;
    while (!__atomic_load_n(&gate, __ATOMIC_SEQ_CST)) {
        if (rx3_loader.stopping(&stems)) { saw_stopping = 1; return; }
        usleep(1000);
    }
}
static void drop(void *c) { (void)c; discarded++; }
static void *release_stems(void *u) { (void)u; rx3_loader.release(&stems); return 0; }
int main(void) {
    assert(rx3_loader.claim(&stems) && !rx3_loader.claim(&stems));
    assert(rx3_loader.claim(&samples));
    struct rx3_load_job one = {record, drop, (void *)1}, two = {record, drop, (void *)2};
    struct rx3_load_job hold = {blocking, drop, 0};
    assert(!rx3_loader.submit(&stems, &(struct rx3_load_job){0, 0, 0}));
    /* One at a time, in submission order, whoever submitted. */
    assert(rx3_loader.submit(&stems, &one) && rx3_loader.submit(&samples, &two));
    while (ran < 2) usleep(1000);
    assert(order[0] == 1 && order[1] == 2);
    /* A running job keeps release waiting until it sees stopping and returns;
       the owner's queued job is dropped, the other owner's still runs. */
    assert(rx3_loader.submit(&stems, &hold));
    while (ran < 3) usleep(1000);
    assert(rx3_loader.submit(&stems, &one) && rx3_loader.submit(&samples, &two));
    pthread_t releaser; assert(!pthread_create(&releaser, 0, release_stems, 0));
    pthread_join(releaser, 0);
    assert(saw_stopping && discarded == 1);
    assert(!rx3_loader.submit(&stems, &one));
    while (ran < 4) usleep(1000);
    assert(order[3] == 2 && !rx3_loader_pending());
    rx3_loader.release(&samples);
    /* Nobody left: a new owner starts a fresh worker. */
    assert(rx3_loader.claim(&stems) && rx3_loader.submit(&stems, &one));
    while (ran < 5) usleep(1000);
    rx3_loader.release(&stems);
    return 0;
}
""", ['core/services/rx3_loader.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-pthread'])

    def test_audio_stages_order_ownership_and_deck_identity(self):
        self.run_units(HOOKS + r'''
#include "core/services/rx3_audio.h"
static unsigned stream_calls, talkover_calls;
static float seen_by_talkover;
static unsigned long native_stream(void *s, unsigned long p, struct rx3_stereo *o, unsigned long n) {
    (void)s; (void)p; stream_calls++; for (unsigned long i = 0; i < n; i++) o[i].left = 1; return n;
}
static void native_talkover(void *s, void *t, struct rx3_stereo *o, int n) {
    (void)s; (void)t; (void)n; talkover_calls++; seen_by_talkover = o[0].left;
}
static float effect_saw, recorded; static int position_passed;
static void native_operate(void *m, struct rx3_stereo *o, int n, int p) {
    (void)m; (void)n; effect_saw = o[0].left; position_passed = p; o[0].left *= 10;
}
static void native_capture(void *m, const struct rx3_stereo *o, int n) { (void)m; (void)n; recorded = o[0].left; }
static void *original_for(unsigned long a) {
    if (a == 0x0008a52cu) return (void *)native_operate;
    if (a == 0x0008af50u) return (void *)native_capture;
    return a == 0x000c292cu ? (void *)native_stream : (void *)native_talkover;
}
static unsigned deck_seen = 9; static int position_seen;
static void deck_client(unsigned d, const void *r, int p, struct rx3_stereo *o, unsigned n) {
    (void)r; (void)n; deck_seen = d; position_seen = p; assert(o[0].left == 1); /* after the stream */
    o[0].left = 2;
}
static void master_client(struct rx3_stereo *o, unsigned n) { (void)n; o[0].left += 0.5f; }
static void fx_capture(struct rx3_stereo *o, unsigned n) { (void)n; o[0].left = 3; }
static void fx_send(struct rx3_stereo *o, unsigned n) {
    (void)n; assert(rx3_audio.beat_fx_type() == RX3_BEAT_FX_HELIX); o[0].left -= 1;
}
static void fx_ret(struct rx3_stereo *o, unsigned n) { (void)n; o[0].left += 1; }
static const struct rx3_beat_fx_client fx = {fx_capture, fx_send, fx_ret};
static const char owner = 0, other = 0;
int main(void) {
    assert(rx3_audio_owned.claim_deck_stream(&owner, deck_client));
    assert(!rx3_audio_owned.claim_deck_stream(&other, deck_client));
    unsigned long (*stream)(void *, unsigned long, struct rx3_stereo *, unsigned long) = hooked(0x000c292cu);
    /* ARM32 layout: the reader pointer sits at byte 4 of TimeStretch. */
    int reader = 0; uint8_t stretch[16] = {0}; void *pointer = &reader; memcpy(stretch + 4, &pointer, sizeof(pointer));
    struct rx3_stereo out[1] = {{0, 0}};
    /* A reader that names no deck is played but never processed. */
    stream(stretch, 44, out, 1); assert(deck_seen == 9 && out[0].left == 1);
    rx3_audio_track_loading(1); rx3_audio_track_loaded(1, &reader);
    stream(stretch, 44, out, 1); assert(deck_seen == 1 && position_seen == 44 && out[0].left == 2);
    rx3_audio_track_loading(1); deck_seen = 9;
    stream(stretch, 44, out, 1); assert(deck_seen == 9);
    /* The master client runs before the talkover attenuator. */
    assert(rx3_audio_owned.claim_master(&owner, master_client));
    void (*talkover)(void *, void *, struct rx3_stereo *, int) = hooked(0x0009c750u);
    out[0].left = 0; talkover(0, 0, out, 1); assert(seen_by_talkover == 0.5f);
    /* Only the owner releases; release detaches, drains and frees. */
    rx3_audio_owned.release_master(&other); assert(!detached);
    rx3_audio_owned.release_master(&owner); assert(detached == 1 && released == 1);
    rx3_audio_owned.release_deck_stream(&owner); assert(detached == 2 && released == 2);
    assert(rx3_audio_owned.claim_deck_stream(&other, deck_client) && installed == 3);
    /* BEAT FX: the pre-capture records the client's copy, the bus keeps its
       own block; send runs before the effect, ret after it. */
    assert(rx3_audio_owned.claim_beat_fx(&owner, &fx) && installed == 5);
    assert(!rx3_audio_owned.claim_beat_fx(&other, &fx));
    void (*capture)(void *, const struct rx3_stereo *, int) = hooked(0x0008af50u);
    void (*operate)(void *, struct rx3_stereo *, int, int) = hooked(0x0008a52cu);
    /* BeatEffectManager+0x4c names the effect for the client. */
    uint32_t manager[20] = {0}; manager[0x4c / 4] = RX3_BEAT_FX_HELIX;
    out[0].left = 2; capture(manager, out, 1); assert(recorded == 3 && out[0].left == 2);
    operate(manager, out, 1, 1); assert(effect_saw == 1 && out[0].left == 11 && position_passed == 1);
    /* Longer than the copy: recorded as is. */
    static struct rx3_stereo big[RX3_BEAT_FX_CAPTURE_FRAMES + 1];
    big[0].left = 5; capture(manager, big, RX3_BEAT_FX_CAPTURE_FRAMES + 1); assert(recorded == 5);
    rx3_audio_owned.release_beat_fx(&owner); assert(detached == 4 && released == 4);
    return 0;
}
''', ['core/services/rx3_audio.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_no_impossible_sample_leaves_a_module_stage(self):
        # One of them in the player's filters mutes the mixer until a restart.
        self.run_units(HOOKS + r'''
#include "core/services/rx3_audio.h"
#include "core/api/rx3_dsp.h"
static float bad;
static unsigned long native_stream(void *s, unsigned long p, struct rx3_stereo *o, unsigned long n) {
    (void)s; (void)p; for (unsigned long i = 0; i < n; i++) o[i] = (struct rx3_stereo){0.5f, -0.5f}; return n;
}
static struct rx3_stereo seen[4];
static void native_talkover(void *s, void *t, struct rx3_stereo *o, int n) {
    (void)s; (void)t; memcpy(seen, o, (size_t)n * sizeof *o);
}
static void native_operate(void *m, struct rx3_stereo *o, int n, int p) {
    (void)m; (void)p; memcpy(seen, o, (size_t)n * sizeof *o);
}
static void native_capture(void *m, const struct rx3_stereo *o, int n) { (void)m; memcpy(seen, o, (size_t)n * sizeof *o); }
static void *original_for(unsigned long a) {
    if (a == 0x0008a52cu) return (void *)native_operate;
    if (a == 0x0008af50u) return (void *)native_capture;
    return a == 0x000c292cu ? (void *)native_stream : (void *)native_talkover;
}
static void deck_client(unsigned d, const void *r, int p, struct rx3_stereo *o, unsigned n) {
    (void)d; (void)r; (void)p; (void)n; o[2].right = bad;
}
static void any_client(struct rx3_stereo *o, unsigned n) { (void)n; o[1].left = bad; }
static const struct rx3_beat_fx_client fx = {any_client, any_client, any_client};
static const char owner = 0;
int main(void) {
    const float faults[] = {__builtin_nanf(""), -__builtin_nanf(""), __builtin_inff(), -__builtin_inff(), 1e30f, -16.0f};
    assert(rx3_audio_owned.claim_deck_stream(&owner, deck_client));
    assert(rx3_audio_owned.claim_master(&owner, any_client));
    assert(rx3_audio_owned.claim_beat_fx(&owner, &fx));
    unsigned long (*stream)(void *, unsigned long, struct rx3_stereo *, unsigned long) = hooked(0x000c292cu);
    void (*talkover)(void *, void *, struct rx3_stereo *, int) = hooked(0x0009c750u);
    void (*capture)(void *, const struct rx3_stereo *, int) = hooked(0x0008af50u);
    void (*operate)(void *, struct rx3_stereo *, int, int) = hooked(0x0008a52cu);
    int reader = 0; uint8_t stretch[16] = {0}; void *pointer = &reader; memcpy(stretch + 4, &pointer, sizeof(pointer));
    rx3_audio_track_loaded(0, &reader);
    uint32_t manager[20] = {0};
    for (unsigned i = 0; i < sizeof faults / sizeof *faults; i++) {
        struct rx3_stereo out[4], whole[4];
        bad = faults[i];
        stream(stretch, 0, out, 4);
        /* The bad sample goes, its neighbours stay as they were. */
        native_stream(0, 0, whole, 4); whole[2].right = 0; assert(!memcmp(out, whole, sizeof out));
        native_stream(0, 0, whole, 4); whole[1].left = 0;
        native_stream(0, 0, out, 4); talkover(0, 0, out, 4); assert(!memcmp(seen, whole, sizeof seen));
        native_stream(0, 0, out, 4); capture(manager, out, 4); assert(!memcmp(seen, whole, sizeof seen));
        operate(manager, out, 4, 1); assert(!memcmp(seen, whole, sizeof seen) && !memcmp(out, whole, sizeof out));
        assert(rx3_audio_repaired() == 5u && !rx3_audio_repaired());
    }
    /* Loud is not impossible. */
    bad = 15.9f; struct rx3_stereo out[4]; stream(stretch, 0, out, 4);
    assert(out[2].right == bad && !rx3_audio_repaired());
    return 0;
}
''', ['core/services/rx3_audio.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_the_log_says_whether_sound_leaves_the_player(self):
        self.run_units(r'''
extern int printf(const char *, ...);
static int sound_open(const char *, int); static ssize_t sound_read(int, void *, size_t);
#define open sound_open
#define read sound_read
#define close(fd) ((void)(fd))
static char lines[16][400]; static unsigned count;
void log_line(const char *s) { strncpy(lines[count++], s, 399); }
''' + HOOKS + r'''
#include "core/services/rx3_log.h"
void rx3_log_numbers(const struct rx3_log_field *f, unsigned n) {
    char *at = lines[count++]; at[0] = 0;
    for (unsigned i = 0; i < n; i++) { strcat(at, f[i].label); char d[12], *p = d + 11; *p = 0;
        unsigned long v = f[i].value; do *--p = (char)('0' + v % 10); while (v /= 10); strcat(at, p); }
}
unsigned int rx3_audio_repaired(void) { return 7; }
#include "core/services/rx3_output.c"
static float master[128], phones[128], booth[128]; static uint64_t now = 1000; static unsigned spent = 200;
static void native(void *s, const float **i, int in, float **o, int out, int n) {
    (void)s; (void)i; (void)in; (void)out; (void)n; assert(o[0] == master); now += spent;
}
static void *original_for(unsigned long a) { assert(a == 0x00044534u); return (void *)native; }
static uint64_t clock_us(void) { return now; }
static const char *card, *status; static int fd_of;
static int sound_open(const char *path, int flags) {
    (void)flags;
    if (!card || memcmp(path, "/proc/asound/card1/", 19)) return -1;
    return fd_of = strstr(path, "/id") ? 3 : strstr(path, "/pcm0p/sub0/status") ? 4 : -1;
}
static ssize_t sound_read(int fd, void *to, size_t n) {
    const char *from = fd == 3 ? card : status; size_t l = strlen(from); assert(l < n); memcpy(to, from, l); return (ssize_t)l;
}
int main(void) {
    rx3_output_install(clock_us); rx3_output_report(); assert(!count);   /* nothing ran */
    void (*call)(void *, const float **, int, float **, int, int) = hooked(0x00044534u);
    float *out[3] = {master, phones, booth};
    /* A device to a channel, both sides in it: the loudest sample is the very last. */
    for (int i = 0; i < 128; i++) { master[i] = i == 127 ? -0.5f : 0.1f; phones[i] = 0.75f; booth[i] = 0.25f; }
    for (int i = 0; i < 10; i++) { call(0, 0, 0, out, 3, 64); now += 1251; }
    rx3_output_report();
    assert(count == 1 && !strcmp(lines[0], "output x1000: master 500, headphones 750, booth 250; longest block us 200, "
        "longest wait us 1451, late 0, impossible 0, repaired 7"));
    /* Values start again; a late block and a mixer that gives no number are told. */
    memset(master, 0, sizeof master); master[5] = __builtin_nanf(""); now += 3000;
    call(0, 0, 0, out, 3, 64); rx3_output_report();
    assert(count == 2 && strstr(lines[1], "master 0, headphones 750") && strstr(lines[1], "late 1, impossible 1"));
    /* An output the player has not opened is not read. */
    out[1] = 0; call(0, 0, 0, out, 1, 64); call(0, 0, 0, out, 3, 64); rx3_output_report();
    assert(count == 3 && strstr(lines[2], "headphones 0, booth 250")); count = 2; out[1] = phones;
    /* The card: said when it stops or its position stands still, not while it runs. */
    card = "cs4344audiorev8\n"; status = "state: RUNNING\nhw_ptr      : 640\nappl_ptr    : 704\n";
    call(0, 0, 0, out, 3, 64); rx3_output_report(); assert(count == 3);
    call(0, 0, 0, out, 3, 64); rx3_output_report(); assert(count == 6 && strstr(lines[4], "not playing"));
    assert(!strcmp(lines[5], "state: RUNNING hw_ptr      : 640 appl_ptr    : 704 "));
    status = "state: RUNNING\nhw_ptr      : 960\n"; call(0, 0, 0, out, 3, 64); rx3_output_report(); assert(count == 7);
    status = "state: XRUN\nhw_ptr      : 1280\n"; call(0, 0, 0, out, 3, 64); rx3_output_report(); assert(count == 10);
    return 0;
}
''', [], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_a_log_line_carries_several_values(self):
        self.run_units(r'''
#include "core/services/rx3_log.h"
int main(void) {
    char path[] = "/tmp/rx3-log-test-XXXXXX", text[600] = {0};
    int fd = mkstemp(path); assert(fd >= 0); setenv("RX3_LOG_FILE", path, 1); rx3_log_configure();
    const struct rx3_log_field two[] = {{"a ", 0}, {", b ", 4294967295ul}};
    rx3_log_numbers(two, 2); rx3_log_number("one = ", 1690);
    static char wide[500]; memset(wide, 'x', 499); rx3_log_number(wide, 5);
    ssize_t got = read(fd, text, sizeof text - 1); assert(got > 0); unlink(path);
    assert(!strncmp(text, "a 0, b 4294967295\none = 1690\nxxx", 32));
    return 0;
}
''', ['core/services/rx3_log.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE'])

    def test_native_replacements_are_retained_once_published(self):
        self.run_units(HOOKS + images_unit() + r'''
static void *original_for(unsigned long a) { (void)a; return (void *)1; }
static const char logo = 0, theme = 0;
static uint16_t dark[4], light[4];
static unsigned drawn;
static void on_drawn(unsigned id) { drawn = id; }
static unsigned fill(unsigned c, unsigned w, unsigned h) { (void)w; (void)h; return c; }
static int waiting = 1;
static int starting(void) { return waiting; }
static const struct rx3_image_policy theirs = {on_drawn, fill, starting};
int main(void) {
    static uint8_t table[RX3_NATIVE_IMAGE_COUNT * 44u];
    /* One policy owner; drawing is reported to it, never for private IDs.
       Released before any table exists, so no firmware pointer is written. */
    assert(!rx3_image_starting());
    assert(rx3_images_owned.claim_variants(&theme, &theirs) && !rx3_images_owned.claim_variants(&logo, &theirs));
    assert(rx3_image_starting()); waiting = 0; assert(!rx3_image_starting()); waiting = 1;
    rx3_image_drawn(0x10); assert(drawn == 0x10);
    rx3_image_drawn(0x1700); assert(drawn == 0x10);
    assert(!rx3_images.variants_ready() && !rx3_images.light_active());
    rx3_images_owned.release_variants(&theme); assert(released == 1 && !rx3_image_starting());
    assert(rx3_images_owned.replace_native(&logo, 0x63f, dark, light, 2, 2));
    assert(!rx3_images_owned.replace_native(&theme, 0x63f, dark, 0, 2, 2));
    assert(!rx3_images_owned.replace_native(&logo, RX3_NATIVE_IMAGE_COUNT, dark, 0, 2, 2));
    assert(rx3_image_contributions() == 1 && rx3_images.replaced(0x63f) && !rx3_images.replaced(0x100));
    /* Before publication the core frees its copies. */
    assert(rx3_images_owned.release_native(&logo) && !rx3_image_contributions());
    assert(!rx3_images.replaced(0x63f));
    assert(rx3_images_owned.replace_native(&logo, 0x63f, dark, light, 2, 2));
    rx3_image_install_replacements(table, 0);
    uint8_t *record = table + 0x63f * 44u; uint16_t w; memcpy(&w, record + 4, 2);
    assert(w == 2 && record[0x18] == 2);
    /* The record points at the core's copy, not at the caller's array. */
    uint32_t offset; memcpy(&offset, record + 0x20, 4);
    assert(offset != (uint32_t)(unsigned long)dark - (uint32_t)(unsigned long)table);
    rx3_image_publish_tables(table, 0, 0);
    /* Once a published table points at them, they stay. */
    assert(!rx3_images_owned.release_native(&logo) && rx3_images.replaced(0x63f));
    assert(!rx3_images_owned.replace_native(&theme, 0x100, dark, 0, 2, 2));
    /* Replaced records never reach a conversion policy. */
    struct rx3_native_image native;
    assert(!rx3_images.native_image(0x63f, &native));
    return 0;
}
''', [], IMAGES_FLAGS)

    def test_a_fill_reaches_the_screen_as_light_as_a_window(self):
        self.run_units(HOOKS + images_unit() + r'''
static unsigned stock, seen[3], fails, unset;
static int at[4];
static int player_fill(void *target, const uint8_t *rect) { (void)target; assert(rect); stock++; return 7; }
static void *original_for(unsigned long a) { (void)a; return (void *)player_fill; }
static int set_colour(void *s, uint8_t r, uint8_t g, uint8_t b, uint8_t a) {
    assert(s && a == 0xff); seen[0] = r; seen[1] = g; seen[2] = b; return (int)unset;
}
static int draw(void *s, int x, int y, int w, int h) { assert(s); at[0] = x; at[1] = y; at[2] = w; at[3] = h; return (int)fails; }
static unsigned lighter(unsigned c, unsigned w, unsigned h) { return w == 5 && h == 6 ? 27u << 16 | 55u << 8 | 27u : c; }
static const struct rx3_image_policy theirs = {0, lighter, 0};
int main(void) {
    static const char theme = 0;
    static _Alignas(8) uint8_t surface[HW_FILL_DRAW + sizeof(void *)], target[HW_FILL_SURFACE + 4u + sizeof(void *)];
    int (*colour_call)(void *, uint8_t, uint8_t, uint8_t, uint8_t) = set_colour; int (*draw_call)(void *, int, int, int, int) = draw;
    void *to = surface; memcpy(surface + HW_FILL_COLOUR, &colour_call, sizeof(void *)); memcpy(surface + HW_FILL_DRAW, &draw_call, sizeof(void *));
    memcpy(target + HW_FILL_SURFACE, &to, sizeof(to));
    uint8_t rect[12]; int corner[2] = {-3, 40}; uint16_t size[2] = {5, 6}; memcpy(rect, corner, 8); memcpy(rect + 8, size, 4);
    assert(rx3_images_owned.claim_variants(&theme, &theirs) && fill_widened);
    /* Dark: the player's fill, untouched. */
    assert(fill_hooked(target, rect) == 7 && stock == 1);
    /* Light: 27 of 31 is 222 on a display, not 216. The player's own answer. */
    light_selected = 1; colour_register = 1;
    assert(fill_hooked(target, rect) == 1 && stock == 1 && seen[0] == 222 && seen[1] == 223 && seen[2] == 222);
    assert(at[0] == -3 && at[1] == 40 && at[2] == 5 && at[3] == 6 && colour_register == (27u << 16 | 55u << 8 | 27u));
    /* A colour the theme leaves alone is the player's to draw. */
    size[0] = 9; memcpy(rect + 8, size, 4); colour_register = 3; assert(fill_hooked(target, rect) == 7 && stock == 2 && colour_register == 3);
    /* A surface that refuses, or is not there: the player fills after all. */
    size[0] = 5; memcpy(rect + 8, size, 4);
    colour_register = 1; fails = 1; assert(fill_hooked(target, rect) == 7 && stock == 3); fails = 0;
    colour_register = 1; unset = 1; assert(fill_hooked(target, rect) == 7 && stock == 4); unset = 0;
    to = 0; memcpy(target + HW_FILL_SURFACE, &to, sizeof(to)); colour_register = 1; assert(fill_hooked(target, rect) == 7 && stock == 5);
    to = surface; memcpy(target + HW_FILL_SURFACE, &to, sizeof(to));
    /* A player whose routine looks different keeps it, with the new colour. */
    rx3_images_owned.release_variants(&theme); fill_code[1]++;
    assert(rx3_images_owned.claim_variants(&theme, &theirs) && !fill_widened);
    light_selected = 1; colour_register = 1; assert(fill_hooked(target, rect) == 7 && stock == 6 && colour_register == (27u << 16 | 55u << 8 | 27u));
    return 0;
}
''', [], IMAGES_FLAGS)

    def test_a_stock_picture_takes_its_number_from_another(self):
        self.run_units(HOOKS + r'''
#include "core/services/rx3_images.h"
static void *original_for(unsigned long a) { (void)a; return (void *)1; }
static const char jumps = 0;
/* Offsets are 32 bits on the deck, so the pixels sit beside their table. */
static struct { uint8_t table[RX3_NATIVE_IMAGE_COUNT * 44u]; uint16_t pixels[4][24], copies[4][24]; } s;
static unsigned copied;
void *near_mmap(void *a, size_t n, int p, int f, int d, off_t o) {
    (void)a; (void)p; (void)f; (void)d; (void)o; assert(n <= sizeof(s.copies[0]) && copied < 4);
    return s.copies[copied++];
}
static void picture(unsigned image, unsigned at, uint16_t height, uint8_t format, uint16_t value) {
    uint8_t *record = s.table + image * 44u;
    uint16_t width = 6;
    uint32_t offset = (uint32_t)((uint8_t *)s.pixels[at] - s.table);
    memcpy(record + 4, &width, 2); memcpy(record + 6, &height, 2); memcpy(record + 0x20, &offset, 4);
    record[0x18] = format;
    for (unsigned i = 0; i < 24; i++) s.pixels[at][i] = (uint16_t)(value + i);
}
int main(void) {
    picture(0x20, 0, 4, 2, 100); picture(0x21, 1, 4, 2, 200); picture(0x22, 2, 3, 2, 300); picture(0x23, 3, 4, 2, 400);
    assert(!rx3_images_owned.splice_native(&jumps, 0x20, 0x20, 2, 2));
    assert(!rx3_images_owned.splice_native(&jumps, RX3_NATIVE_IMAGE_COUNT, 0x21, 2, 2));
    assert(rx3_images_owned.splice_native(&jumps, 0x20, 0x21, 2, 2));
    assert(!rx3_images_owned.splice_native(&jumps, 0x20, 0x21, 2, 2));
    /* Nothing is promised before a table holds it, and an owner may leave. */
    assert(!rx3_images.spliced(0x20) && rx3_image_contributions() == 1);
    assert(rx3_images_owned.release_native(&jumps) && !rx3_image_contributions());
    /* Another height, or a column past the edge: the picture stays as it is. */
    assert(rx3_images_owned.splice_native(&jumps, 0x21, 0x22, 2, 2));
    assert(rx3_images_owned.splice_native(&jumps, 0x23, 0x20, 5, 2));
    assert(rx3_images_owned.splice_native(&jumps, 0x20, 0x21, 2, 2));
    rx3_image_install_replacements(s.table, 0);
    rx3_image_publish_tables(s.table, 0, 0);
    assert(rx3_images.spliced(0x20) && !rx3_images.spliced(0x21) && !rx3_images.spliced(0x23) && copied == 1);
    /* The player's own pixels are read, never written. */
    for (unsigned i = 0; i < 24; i++) assert(s.pixels[0][i] == 100 + i && s.pixels[1][i] == 200 + i);
    struct rx3_native_image native;
    /* The theme converts it like any picture: a splice is not a replacement. */
    assert(!rx3_images.replaced(0x20) && rx3_images.native_image(0x20, &native));
    assert(native.width == 6 && native.height == 4 && native.format == 2);
    assert(native.pixels == s.copies[0]);
    for (unsigned y = 0; y < 4; y++) for (unsigned x = 0; x < 6; x++)
        assert(native.pixels[y * 6 + x] == (y && y < 3 && x >= 2 && x < 4 ? 200u : 100u) + y * 6 + x);
    /* Published: they stay, and nothing else comes in. */
    assert(!rx3_images_owned.release_native(&jumps) && rx3_images.spliced(0x20));
    assert(!rx3_images_owned.splice_native(&jumps, 0x24, 0x21, 2, 2));
    return 0;
}
''', ['core/services/rx3_images.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function', '-Dmmap=near_mmap'])

    def test_stock_pictures_stand_in_for_others(self):
        self.run_units(HOOKS + r'''
#include "core/services/rx3_images.h"
static void *original_for(unsigned long a) { (void)a; return (void *)1; }
static const char list = 0, other = 0;
static struct { uint8_t table[RX3_NATIVE_IMAGE_COUNT * 44u]; uint16_t pixels[8][24]; } s;
static void picture(unsigned image, unsigned at, uint16_t height, uint8_t format) {
    uint8_t *record = s.table + image * 44u;
    uint16_t width = 6;
    uint32_t offset = (uint32_t)((uint8_t *)s.pixels[at] - s.table);
    memcpy(record + 4, &width, 2); memcpy(record + 6, &height, 2); memcpy(record + 0x20, &offset, 4);
    record[0x18] = format;
    for (unsigned i = 0; i < 24; i++) s.pixels[at][i] = (uint16_t)(at * 100 + i);
}
static const uint16_t *shown(unsigned image) {
    uint32_t offset; memcpy(&offset, s.table + image * 44u + 0x20, 4); return (const uint16_t *)(s.table + offset);
}
int main(void) {
    for (unsigned i = 0; i < 8; i++) picture(0x20 + i, i, i == 6 ? 3 : 4, i == 7 ? 1 : 2);
    assert(!rx3_images_owned.alias_native(0, 0x20, 0x24, 4) && !rx3_images_owned.alias_native(&list, 0x20, 0x24, 0));
    assert(!rx3_images_owned.alias_native(&list, 0x20, 0x23, 4) && !rx3_images_owned.alias_native(&list, 0x23, 0x20, 4));
    assert(!rx3_images_owned.alias_native(&list, 0x20, RX3_NATIVE_IMAGE_COUNT - 3, 4));
    assert(!rx3_images_owned.alias_native(&list, RX3_NATIVE_IMAGE_COUNT - 3, 0x20, 4));
    /* One owner a picture, sixteen runs, and an owner may leave. */
    assert(rx3_images_owned.alias_native(&list, 0x20, 0x24, 4) && !rx3_images_owned.alias_native(&other, 0x23, 0x30, 2));
    for (unsigned i = 0; i < 15; i++) assert(rx3_images_owned.alias_native(&other, 0x40 + i, 0x60, 1));
    assert(!rx3_images_owned.alias_native(&other, 0x80, 0x60, 1) && rx3_image_contributions() == 16);
    assert(rx3_images_owned.release_native(&other) && rx3_image_contributions() == 1);
    rx3_image_install_replacements(s.table, 0);
    rx3_image_install_replacements(s.table, 1);
    rx3_image_publish_tables(s.table, 0, 0);
    /* Another size, another format: those stay as they are, and nobody's pixels are written. */
    assert(shown(0x20) == s.pixels[4] && shown(0x21) == s.pixels[5]);
    assert(shown(0x22) == s.pixels[2] && shown(0x23) == s.pixels[3] && shown(0x24) == s.pixels[4]);
    for (unsigned at = 0; at < 8; at++) for (unsigned i = 0; i < 24; i++) assert(s.pixels[at][i] == at * 100 + i);
    /* The theme converts it like any picture. Published: it stays. */
    struct rx3_native_image native;
    assert(!rx3_images.replaced(0x20) && rx3_images.native_image(0x20, &native) && native.pixels == s.pixels[4]);
    assert(!rx3_images_owned.release_native(&list) && !rx3_images_owned.alias_native(&list, 0x28, 0x40, 1));
    return 0;
}
''', ['core/services/rx3_images.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function'])

    def test_a_stock_picture_is_gone_over_on_a_copy(self):
        self.run_units(HOOKS + r'''
#include "core/services/rx3_images.h"
static void *original_for(unsigned long a) { (void)a; return (void *)1; }
static struct { uint8_t table[RX3_NATIVE_IMAGE_COUNT * 44u]; uint16_t pixels[3][24], copies[4][24]; } s;
static unsigned copied, seen;
void *near_mmap(void *a, size_t n, int p, int f, int d, off_t o) {
    (void)a; (void)p; (void)f; (void)d; (void)o; assert(n <= sizeof(s.copies[0]) && copied < 4);
    return s.copies[copied++];
}
int near_munmap(void *a, size_t n) { (void)a; (void)n; copied--; return 0; }
static void picture(unsigned image, unsigned at, uint8_t format) {
    uint8_t *record = s.table + image * 44u;
    uint16_t width = 6, height = 4;
    uint32_t offset = (uint32_t)((uint8_t *)s.pixels[at] - s.table);
    memcpy(record + 4, &width, 2); memcpy(record + 6, &height, 2); memcpy(record + 0x20, &offset, 4);
    record[0x18] = format;
    for (unsigned i = 0; i < 24; i++) s.pixels[at][i] = (uint16_t)(at * 100 + i);
}
static int paint(unsigned image, uint16_t *pixels, unsigned width, unsigned height) {
    seen++; assert(width == 6 && height == 4 && pixels != s.pixels[image - 0x20]);
    pixels[3] = 999; return image != 0x21;
}
static const uint16_t *shown(unsigned image) {
    uint32_t offset; memcpy(&offset, s.table + image * 44u + 0x20, 4); return (const uint16_t *)(s.table + offset);
}
int main(void) {
    picture(0x20, 0, 2); picture(0x21, 1, 2); picture(0x22, 2, 9);
    rx3_image_retouch(s.table, 0x20, 0x22, paint);
    /* 0x21 was refused, and 0x22 is not plain pixels: both stay the player's. */
    assert(seen == 2 && copied == 1);
    assert(shown(0x20) == s.copies[0] && shown(0x20)[3] == 999 && shown(0x20)[4] == 4);
    assert(shown(0x21) == s.pixels[1] && shown(0x22) == s.pixels[2]);
    for (unsigned at = 0; at < 3; at++) for (unsigned i = 0; i < 24; i++) assert(s.pixels[at][i] == at * 100 + i);
    return 0;
}
''', ['core/services/rx3_images.c'], ['-D_DEFAULT_SOURCE', '-D_DARWIN_C_SOURCE', '-Wno-unused-function',
                                    '-Dmmap=near_mmap', '-Dmunmap=near_munmap'])


if __name__ == '__main__':
    unittest.main()
