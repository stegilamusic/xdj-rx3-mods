# SPDX-License-Identifier: MPL-2.0
"""Framework clients and shared stem volume semantics, without firmware calls."""
import unittest
from tests import test_framework as framework
from tests import test_runtime_transitions as transitions


class PanelTests(unittest.TestCase):
    run_units = framework.FrameworkTests.run_units
    run_c = transitions.RuntimeTransitionTests.run_c

    def test_public_client_registration_and_ownership(self):
        self.run_units('''
#include "core/api/rx3_module_api.h"
#include "core/services/rx3_panels.h"
static unsigned level;
static unsigned status_kind(unsigned d,unsigned w){(void)d;(void)w;return RX3_PAD_STATUS;}
static unsigned get(unsigned d,unsigned w){(void)d;(void)w;return level;}
static void set(unsigned d,unsigned w,unsigned v,unsigned c){(void)d;(void)w;(void)c;level=v;}
static const struct rx3_pad_widget widgets[]={{RX3_PAD_BUTTON,1},{RX3_PAD_SLIDER,3}};
static const struct rx3_pad_row row={.panel_id=7,.scope=RX3_PAD_SCOPE_DECK,.count=2,
    .widgets=widgets,.slider_get=get,.slider_set=set};
static int start(void){return rx3_framework->panels->register_row(&row);}
static void stop(void){rx3_panels_unregister_row(&row);}
int main(void){
    struct rx3_services services={.panels=&rx3_panels};
    assert((rx3_framework=&services,start())); assert(rx3_panel_count()==1);
    assert(rx3_panel_find(7)==&row); assert((rx3_framework=&services,start()));
    struct rx3_pad_row other=row;
    assert(!services.panels->register_row(&other));
    rx3_panels_unregister_row(&other);assert(rx3_panel_find(7)==&row);
    assert(services.panels->open(7));assert(rx3_panel_take_open()==7);
    assert(rx3_panel_take_open()==0);assert(!services.panels->open(8));
    row.slider_set(0,1,37,0);assert(row.slider_get(1,1)==37);
    assert(services.panels->open(7));stop();assert(rx3_panel_take_open()==0);
    other.panel_id=8;other.slider_set=0;
    assert(!services.panels->register_row(&other));
    const struct rx3_pad_widget status={RX3_PAD_STATUS,1};
    other.widgets=&status;other.count=1;other.kind=status_kind;other.slider_get=0;
    assert(services.panels->register_row(&other));
    rx3_panels_unregister_row(&other);
    other=row;other.count=9;assert(!services.panels->register_row(&other));
    assert(!rx3_panel_count());return 0;
}
''', ['core/services/rx3_panels.c'])

    def test_stem_hybrid_and_pcm_share_one_volume(self):
        self.run_c('''
typedef struct rx3_stereo Float2;
#include "core/api/rx3_panel_api.h"
#include "stems/rx3_stems_decl.h"
static int blink_phase_is_on(void){return 1;}
static int stems_any_deck_loading(void){return 0;}
static void stems_blink_idle(void){}
static void stems_echo_report(unsigned int deck){(void)deck;}
static unsigned int tick;
static unsigned int now_ms(void){return tick;}
#include "stems/rx3_stems_panel.h"
int main(void){
    struct stems_deck_context *c=&stems_decks[0];
    c->selection=0xff;c->status=2;c->reader=c;c->armed=1;c->payload_count=3;
    stems_reset_mix(c);
    assert(stems_live_count(0)==3 && stems_widget_kind(0,0)==RX3_PAD_TOGGLE_SLIDER);
    assert(stems_widget_kind(1,0)==RX3_PAD_BUTTON);
    c->payloads[0].data=c;
    /* VOCAL, INST, DRUMS, left to right. */
    assert(stems_widget_colour(0,0)==0x07e0);
    assert(stems_widget_colour(0,1)==0xf800);
    assert(stems_widget_colour(0,2)==0x001f);
    assert(stems_control_bit(15,3)==0);
    assert(stems_control_bit(3,0)==2 && stems_control_bit(3,1)==1);
    assert(stems_control_bit(7,2)==4 && stems_control_bit(7,3)==0);
    stems_fire(0,0,0);assert(stems_slider_get(0,0)==0 && !(stems_selected(c)&2) && (stems_selected(c)&1));
    assert(!stems_slider_visible(0,0));
    stems_slider_set(0,0,37,1);assert(stems_slider_get(0,0)==37 && stems_is_on(0,0,0));
    tick=9000;assert(stems_slider_visible(0,0));
    stems_slider_set(0,0,100,1);assert(stems_slider_visible(0,0));
    tick=10999;assert(stems_slider_visible(0,0));
    tick=11000;assert(!stems_slider_visible(0,0));
    stems_slider_set(0,0,0,1);assert(!stems_is_on(0,0,0) && !stems_slider_visible(0,0));
    stems_fire(0,0,0);assert(stems_slider_get(0,0)==100 && !stems_slider_visible(0,0));
    stems_slider_set(0,0,1000,1);assert(stems_slider_get(0,0)==100);
    /* Settled 50% on each role reconstructs exactly half of the original. */
    Short2 pcm[300];Float2 out[300];
    for(unsigned i=0;i<300;i++){pcm[i]=(Short2){4096,-4096};out[i]=(Float2){1,-1};}
    for(unsigned j=0;j<3;j++){c->payloads[j].data=pcm;c->payloads[j].frames=300;}
    stems_set_level(c,15,50);stems_mix(c,0,out,300);
    assert(out[299].left==0.5f && out[299].right==-0.5f);
    out[0]=(Float2){1,-1};stems_mix(c,299,out,1);assert(!c->fading && out[0].left==0.5f);
    /* Resetting one deck does not change the other deck's settings. */
    stems_decks[1].selection=0xff;stems_set_mask(&stems_decks[1],15);
    stems_set_level(&stems_decks[1],2,23);stems_reset_mix(c);
    assert(stems_level(&stems_decks[1],2)==23);
    return 0;
}
''')

    def test_key_names_itself_and_every_key_it_leads_to(self):
        panel = transitions.MODULES / "keyshift/rx3_keyshift_panel.h"
        self.run_c(r"""
#include <stdio.h>
#include "core/api/rx3_module_api.h"
static unsigned int keyshift_sync_enabled=1, keyshift_sync_range=1, keyshift_sync_harmonic, keyshift_match_rules;
static const struct rx3_services *rx3_framework;
static int shifts[2], fired, moved, opened;
static int rx3_keyshift_semitones(unsigned d) { return shifts[d]; }
static void rx3_keyshift_change(unsigned d,int by) { fired++;moved=by;shifts[d]+=by; }
#include "keyshift/rx3_keyshift_panel.h"
static struct rx3_harmonic_reference reference(void) {
    int key=keyshift_current_key(1);unsigned mask=0;
    for(int i=0;i<24;i++)if(rx3_camelot_compatible(key,i))mask|=1u<<i;
    return (struct rx3_harmonic_reference){1,key,mask};
}
static int open_panel(unsigned id) { assert(id==KEYSHIFT_PANEL);opened++;keyshift_activate(1);return 1; }
static const struct rx3_browse_service browse={.reference=reference};
static const struct rx3_panel_service panels={.open=open_panel};
static const struct rx3_services services={.browse=&browse,.panels=&panels};
static int marked;
static int keyshift_effective_marked(unsigned d) { (void)d; return marked; }
static int keyshift_tempo_semitones(unsigned d) { (void)d; return 0; }
static void equal(const uint16_t *text, const char *wanted) {
    while (*wanted) assert(*text++==(unsigned char)*wanted++);
    assert(!*text);
}
static unsigned press(unsigned deck,unsigned pad,unsigned operation,unsigned mode) {
    struct rx3_pad_event e={.code=0x4117u+pad,.deck=deck,.operation=operation,.pad_mode=mode};
    return (unsigned)keyshift_pad(&e);
}
static unsigned key(unsigned deck,unsigned mode,unsigned shift,unsigned now) {
    return keyshift_mode_key(&(struct rx3_mode_event){.mode=mode,.deck=deck,.shift=shift,.pad_mode=now});
}
static struct rx3_light light(unsigned deck,unsigned pad) {
    struct rx3_light l={RX3_LIGHT_NATIVE,0x123456};keyshift_light(deck,pad,&l);return l;
}
static void lit(unsigned full) {
    for(unsigned pad=0;pad<8;pad++) {
        struct rx3_light l=light(0,pad);
        assert(l.state==(pad==full?RX3_LIGHT_ON:RX3_LIGHT_DIM) && l.rgb==(pad<3?0xffffffu:0u));
    }
}
int main(void) {
    rx3_framework=&services;
    for (int k=0;k<24;k++) for(int shift=-12;shift<=12;shift++) {
        keyshift_track_key[0]=k;shifts[0]=shift;
        uint16_t labels[3][12];keyshift_format_labels(labels,k,shift,0);
        equal(labels[0],"-1");equal(labels[2],"+1");
        equal(labels[1],rx3_key_name(rx3_harmonic_shifted(k,shift)));
        /* Under an end the key it leads to, or nothing at the end of the travel. */
        for(unsigned part=0;part<3;part+=2) {
            int delta=part?1:-1;const uint16_t *note=keyshift_note(0,0,part);
            if (shift+delta < -12 || shift+delta > 12) assert(!note);
            else equal(note,rx3_key_name(rx3_harmonic_shifted(k,shift+delta)));
        }
        /* Under the current key, how far it is from the track's own. */
        char away[8];snprintf(away,sizeof(away),shift>0?"+%d":"%d",shift);equal(keyshift_note(0,0,1),away);
        int range=0;assert(keyshift_travel(0,0,&range)==shift && range==12);
        keyshift_travel(0,1,&range);assert(!range);
        /* Only the current key is lit, always. */
        for(unsigned part=0;part<3;part++) assert(keyshift_is_on(0,0,part)==(part==1));
    }
    /* Am: a semitone down is Abm, up is Bbm; a tempo between two keys marks them. */
    keyshift_track_key[0]=14;shifts[0]=0;
    equal(keyshift_note(0,0,0),"Abm");equal(keyshift_note(0,0,2),"Bbm");equal(keyshift_note(0,0,1),"0");
    marked=1;equal(keyshift_note(0,0,2),"Bbm~");marked=0;
    /* KEY SYNC names its target and the move, and nothing when it has none. */
    keyshift_track_key[1]=4;assert(keyshift_match_delta(0)==1);equal(keyshift_note(0,1,0),"Bbm (+1)");
    keyshift_track_key[1]=14;assert(!keyshift_note(0,1,0) && !keyshift_is_on(0,1,0));
    keyshift_sync_harmonic=1;assert(keyshift_is_on(0,1,0));keyshift_sync_harmonic=0;
    /* An unknown key still tells the shift. */
    keyshift_track_key[0]=-1;shifts[0]=-3;
    assert(!keyshift_note(0,0,0) && !keyshift_note(0,0,2));equal(keyshift_note(0,0,1),"-3");
    assert(!keyshift_note(2,0,0) && !keyshift_note(0,0,3) && !keyshift_note(0,2,0));

    /* The pads. Without SHIFT the key and its pads are the player's. */
    keyshift_track_key[0]=keyshift_track_key[1]=14;shifts[0]=0;keyshift_sync_enabled=0;
    assert(!key(0,3,0,3) && !opened && !press(0,0,0,3) && !press(0,0,2,3) && !fired);
    for(unsigned pad=0;pad<8;pad++) assert(light(0,pad).state==RX3_LIGHT_NATIVE);
    /* SHIFT opens the panel; from another mode the player still turns to BEAT JUMP. */
    assert(key(0,3,1,0)==RX3_MODE_KEEP_PANEL && opened==1);
    assert(press(0,2,0,3) && fired==1 && moved==1 && press(0,2,2,3) && fired==1);
    lit(2);assert(press(0,0,0,3) && moved==-1);lit(1);
    press(0,0,0,3);press(0,0,0,3);lit(0);assert(shifts[0]==-2);
    assert(press(0,1,0,3) && moved==2 && !shifts[0]);lit(1);
    /* A pad with nothing on it is the panel's all the same. */
    fired=0;for(unsigned pad=3;pad<8;pad++) assert(press(0,pad,0,3) && press(0,pad,2,3));
    assert(!fired);
    /* The other deck keeps its own pads and lights, and so does another page. */
    assert(!press(1,0,0,3) && light(1,0).state==RX3_LIGHT_NATIVE && !press(0,7,0,0) && !fired);
    /* A press held while the pads go back still ends here. */
    assert(press(0,2,0,3) && key(0,0,0,3)==0 && press(0,2,2,3) && !press(0,2,0,3) && !press(0,2,2,3));
    /* Already in BEAT JUMP, the player does not see the press: it would turn the page. */
    shifts[0]=0;assert(key(0,3,1,3)==(RX3_MODE_KEEP_PANEL|RX3_MODE_TAKEN) && press(0,0,0,3) && press(0,0,2,3));
    assert(key(0,3,0,3)==RX3_MODE_TAKEN && !press(0,0,0,3));
    /* Closed from the screen, it has no pads left. Opened by touch, it takes none. */
    key(0,3,1,3);keyshift_activate(0);assert(!press(0,0,0,3) && light(0,0).state==RX3_LIGHT_NATIVE);
    keyshift_activate(1);assert(!press(0,0,0,3));
    /* Pad 4 is KEY SYNC when the panel has it: dim with a key to offer, lit when the decks mix. */
    keyshift_sync_enabled=1;keyshift_track_key[1]=4;shifts[0]=shifts[1]=0;key(0,3,1,3);
    assert(light(0,3).state==RX3_LIGHT_DIM && light(0,3).rgb==0xffffffu && !light(0,4).rgb);
    fired=0;assert(press(0,3,0,3) && fired==1 && moved==1);
    assert(!light(0,3).rgb);keyshift_sync_harmonic=1;assert(light(0,3).state==RX3_LIGHT_ON && light(0,3).rgb);
    return 0;
}
""")

    def test_native_fill_keeps_all_three_components(self):
        core = transitions.MODULES / "core/rx3_core_hook.c"
        self.run_c(transitions.function(core, "pad_native_fill_colour") + r"""
int main(void) {
    assert(pad_native_fill_colour(0xff0000)==0x00001f);
    assert(pad_native_fill_colour(0x00ff00)==0x003f00);
    assert(pad_native_fill_colour(0x0000ff)==0x1f0000);
    assert(pad_native_fill_colour(0xffffff)==0x1f3f1f);
    assert(pad_native_fill_colour(0)==0);
    return 0;
}
""")

    def test_weighted_controls_fill_the_row(self):
        self.run_c('''
#include "core/ui/rx3_pad_layout.h"
int main(void){
    unsigned char weights[5]={1,2,2,2,2};struct rx3_pad_cell cells[8];
    for(int span=100;span<1300;span++){
        assert(rx3_pad_solve(weights,5,19,span,cells)==5);
        assert(cells[0].x1==19 && cells[4].x2==19+span-1);
        for(int i=0;i<5;i++){
            assert(rx3_pad_slider_value(cells[i],cells[i].x1,100)==0);
            assert(rx3_pad_slider_value(cells[i],cells[i].x2,100)==100);
        }
    }return 0;
}
''')
