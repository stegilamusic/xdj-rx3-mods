# SPDX-License-Identifier: MPL-2.0
import pathlib
import json
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from app.services import browse_columns
from app.localization import LocalizedError
from app.ui.bridge import Bridge
from app.runtime import build
from tests import test_framework
import tempfile

class BrowseColumnsTests(unittest.TestCase):
    run_units = test_framework.FrameworkTests.run_units

    def test_added_and_preserved_fields_share_one_metadata_request(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static unsigned requests,streams,position,freed;
static int meta(void *db,unsigned kind,unsigned id){assert(db && kind==2 && id==42);requests++;return 2;}
static int rec(void *db,unsigned k,unsigned *f,unsigned n,unsigned x,unsigned y,unsigned z) {
    (void)db;assert(k==2 && *f==0 && n==2 && !x && y==2 && !z);streams++;position=0;return 1;
}
static int next(void *db,uint32_t *r,int a,void *b){(void)db;assert(!a && !b);r[2]=position++?7:13;return 1;}
static uint16_t *fmt(uint32_t a,uint32_t b,unsigned kind,unsigned flags) {
    (void)a;(void)b;assert(flags==65535);
    static uint16_t bpm[]={'1','2','8','.','0',' ','b','p','m',0},artist[]={'D','J',0};
    return kind==13?bpm:artist;
}
static void done(void *db){assert(db);}
static void drop(void *p){assert(p);freed++;}
static unsigned refreshed;static uint16_t shown;
static void native_refresh(void){shown=*heading_category;refreshed++;}
int main(void) {
    assert(semantic_field(52,7)==7 && semantic_field(120,13)==13);
    assert(semantic_field(52,0)==15 && semantic_field(15,7)==15);
    uint8_t page[0x100]={0};put_half(page+0x9a,52);put_half(page+0xb0,7);
    assert(page_field(page,3,0)==7 && page_field(page,2,0)==15 && page_field(page,2,13)==13);
    uint16_t global=52;heading_category=&global;original_refresh=native_refresh;
    secondary_field=7;track_list=1;refresh_all();assert(shown==7 && global==52);
    global=15;refresh_all();assert(shown==15 && global==15);
    track_list=0;global=120;refresh_all();assert(shown==120 && global==120 && refreshed==3);
    track_list=1;global=100;secondary_field=13;refresh_all();assert(shown==13 && global==100);
    secondary_field=10;refresh_all();assert(shown==100 && global==100);
    uint32_t db[8]={0};uint16_t bpm[128],artist[128];
    metadata=meta;records=rec;next_record=next;format=fmt;skip=done;free_text=drop;
    values_for(db,42,1,13,bpm,7,artist);
    assert(requests==1 && streams==1 && freed==2);
    assert(bpm[4]=='0' && !bpm[5] && artist[0]=='D' && artist[1]=='J');
    values_for(db,42,1,15,bpm,0,artist);assert(requests==1 && bpm[0]=='A' && bpm[1]=='b' && bpm[2]=='m');
    values_for(db,42,1,13,bpm,13,artist);
    assert(requests==2 && freed==3 && !memcmp(bpm,artist,12));
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'rbp keeps 32-bit pointers: needs a non-PIE Linux build')
    def test_rating_shows_the_native_stars_like_any_other_field(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static unsigned requests,streams,formats,text_frees,item_frees,drains,number,missing;
static uint32_t *current;
static int meta(void *db,unsigned kind,unsigned id){assert(db && kind==2 && id==42);requests++;return 1;}
static uint8_t *cancelled;
static int native_rows(void *context,void *message,void *request){(void)context;(void)message;(void)request;return 1;}
static int rec(void *db,unsigned k,unsigned *f,unsigned n,unsigned x,unsigned y,unsigned z) {if(cancelled)*cancelled=1;
    assert(db && k==2 && !*f && n==1 && !x && y==1 && !z);streams++;return 1;
}
/* Firmware 1.19 on an XDJ-RX3: the rating record carries the 0..5 value in
 * r[0] and a pointer in r[1]; ConvertRKey2RStr returns five U+2605/U+2606. */
static int next(void *db,uint32_t *r,int a,void *b) {
    assert(db && !a && !b);r[0]=number;r[1]=0x2e48f708u;r[2]=10;r[7]=1;current=r;return 1;
}
static uint16_t text[6];
static uint16_t *fmt(uint32_t a,uint32_t b,unsigned kind,unsigned flags) {
    assert(a==number && b==0x2e48f708u && kind==10 && flags==65535);formats++;
    current[0]=current[1]=0xffffffffu;
    for(unsigned i=0;i<5;i++)text[i]=i<number?0x2605:0x2606;
    text[5]=0;return missing?0:text;
}
static void drop_text(void *p){assert(p==text);text_frees++;}
static void drop_item(void *p){assert(p==(void *)1);item_frees++;}
static void drain(void *db){assert(db);drains++;}
static unsigned key_of(void *db,unsigned id){assert(db && id==42);return missing?0:7;}
static int stars(const uint16_t *value,unsigned filled) {
    for(unsigned i=0;i<5;i++)if(value[i]!=(i<filled?0x2605:0x2606))return 0;
    return !value[5];
}
int main(void) {
    static uint32_t db[8];uint16_t value[128],other[128];
    metadata=meta;records=rec;next_record=next;format=fmt;
    free_text=drop_text;free_item=drop_item;skip=drain;
    assert(!local_field(10) && sort_for_field(10)==5);
    /* Every rating, the empty one included, is the firmware's own text. */
    for(number=0;number<=5;number++) {
        unsigned before=requests;
        assert(values_for(db,42,0,10,value,0,other));
        assert(requests==before+1 && streams==requests && formats==requests);
        assert(item_frees==requests && drains==requests && text_frees==requests);
        assert(stars(value,number));
    }
    /* Rating in the native column is copied unchanged; one format call. */
    number=4;unsigned formats_before=formats;
    assert(values_for(db,42,0,10,value,10,other));
    assert(stars(value,4) && stars(other,4) && formats==formats_before+1);
    /* No text means unknown: not complete, nothing shown, still released. */
    missing=1;unsigned freed=text_frees;
    assert(!values_for(db,42,0,10,value,0,other) && !value[0] && text_frees==freed);
    assert(item_frees==requests && drains==requests);
    /* Rating stays on the generic metadata path and shares its cache. */
    uint8_t row[532]={0};unsigned context=0;
    metadata_bind(&context,db,1,2,4,10,0);
    missing=0;number=3;unsigned before=requests;
    metadata_values(db,42,row,0,10,value,0,other);
    assert(requests==before+1 && stars(value,3));
    metadata_values(db,42,row,0,10,value,0,other);
    assert(requests==before+1 && stars(value,3));
    /* An unknown rating is not cached: the next draw asks again. */
    invalidate_metadata();metadata_bind(&context,db,1,2,4,10,0);missing=1;
    before=requests;
    metadata_values(db,42,row,0,10,value,0,other);
    metadata_values(db,42,row,0,10,value,0,other);
    assert(requests==before+2 && !value[0]);
    /* Zero stars reach the row as five empty stars; unknown as U+2014. */
    static uint8_t connection[0xb98];uint8_t context_rows[0x18000]={0},message[8192]={0};
    db[0]=(unsigned long)connection;
    put_word(context_rows+0x6f3c,(unsigned long)db);
    put_word(context_rows+0x17ea8,1);put_word(context_rows+0x17eac,42);put_half(context_rows+0x17eb0,4);
    const uint16_t caption[]={'R',0};choice.field=10;choice.caption=caption;track_key=key_of;
    for(unsigned pass=0;pass<2;pass++) {
        memset(message,0,sizeof(message));invalidate_metadata();
        put_word(message+0x1c,68);put_half(message+0x80,2);
        put_half(message+0x84,13);put_half(message+0x98,1);put_half(message+0x9a,'B');
        put_half(message+0x9c,13);put_half(message+0xb0,1);put_half(message+0xb2,'0');
        number=0;missing=pass;before=requests;process(context_rows,message,&column_rows,0);
        unsigned entry=0x84+22+half(message+0x98)*2;
        assert(track_list && requests==before+1);
        if(!pass) {
            /* The text, SEP, five stars, KEY, the key, END and SEP. */
            assert(half(message+entry+20)==12);
            for(unsigned i=0;i<5;i++)assert(half(message+entry+26+i*2)==0x2606);
            assert(half(message+entry+36)==KEY && half(message+entry+38)=='F' && half(message+entry+40)=='m');
        } else {
            assert(half(message+entry+20)==7 && half(message+entry+26)==0x2014);
            assert(half(message+entry+28)==KEY && half(message+entry+30)==0x2014);
        }
    }
    /* A LOAD that cancels the request while the page asks for a field: the
     * player sends the message whatever the flag says, then frees it if it is
     * set. The message must leave whole, and the flag must not outlive it. */
    memset(message,0,sizeof(message));invalidate_metadata();
    put_word(message+0x1c,68);put_half(message+0x80,2);
    put_half(message+0x84,13);put_half(message+0x98,1);put_half(message+0x9a,'B');
    put_half(message+0x9c,13);put_half(message+0xb0,1);put_half(message+0xb2,'0');
    number=3;missing=0;original_rows=native_rows;column=&column_rows;cancelled=context_rows+0x14;before=requests;
    assert(rows(context_rows,message,0)==1 && requests==before+1);
    assert(!context_rows[0x14] && half(message+0x84+22+half(message+0x98)*2+26)==0x2605);
    return 0;
}
''', [], flags=('-Wno-unused-function','-fno-pie','-no-pie'))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'rbp keeps 32-bit pointers: needs a non-PIE Linux build')
    def test_sorted_by_rating_the_native_column_keeps_the_bpm(self):
        self.run_units(r"""
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static unsigned position,keys;
static int meta(void *db,unsigned kind,unsigned id){assert(db && kind==2 && id==42);return 2;}
static int rec(void *db,unsigned k,unsigned *f,unsigned n,unsigned x,unsigned y,unsigned z){(void)db;(void)k;(void)f;(void)n;(void)x;(void)y;(void)z;position=0;return 1;}
static int next(void *db,uint32_t *r,int a,void *b){(void)db;(void)a;(void)b;r[0]=3;r[2]=position++?10:13;return 1;}
static uint16_t *fmt(uint32_t a,uint32_t b,unsigned kind,unsigned flags) {
    (void)a;(void)b;(void)flags;
    static uint16_t bpm[16],stars[8];
    static const uint16_t b0[]={'1','2','4','.','0',' ','b','p','m',0},s0[]={0x2605,0x2605,0x2605,0x2606,0x2606,0};
    memcpy(bpm,b0,sizeof(b0));memcpy(stars,s0,sizeof(s0));
    return kind==13?bpm:stars;
}
static void done(void *db){(void)db;}
static void drop(void *p){(void)p;}
static unsigned get_key(void *db,unsigned id){(void)db;assert(id==42);keys++;return 7;}
static uint8_t context_rows[0x18000],message[8192];
static void page(unsigned category,unsigned field) {
    choice.field=field;
    memset(message,0,sizeof(message));invalidate_metadata();
    put_word(message+0x1c,68);put_half(message+0x80,2);
    put_half(message+0x84,category);put_half(message+0x98,1);put_half(message+0x9a,'R');
    put_half(message+0x9c,category);put_half(message+0xb0,1);put_half(message+0xb2,'x');
    process(context_rows,message,&column_rows,0);
}
static unsigned native_text(unsigned row,uint16_t *out) {
    unsigned entry=0x84;
    if(row)entry+=22+half(message+0x98)*2;
    unsigned n=0,len=half(message+entry+20);
    while(n<len && half(message+entry+22+n*2)!=SEP){out[n]=half(message+entry+22+n*2);n++;}
    out[n]=0;return half(message+entry);
}
static int same(const uint16_t *a,const char *b) {
    unsigned i=0;for(;b[i];i++)if(a[i]!=(uint8_t)b[i])return 0;
    return !a[i];
}
int main(void) {
    static uint32_t db[8];static uint8_t connection[0xb98];db[0]=(unsigned long)connection;
    metadata=meta;records=rec;next_record=next;format=fmt;skip=done;free_text=drop;track_key=get_key;
    put_word(context_rows+0x6f3c,(unsigned long)db);
    put_word(context_rows+0x17ea8,1);put_word(context_rows+0x17eac,42);put_half(context_rows+0x17eb0,4);
    const uint16_t caption[]={'R',0};choice.caption=caption;
    uint16_t text[256];
    assert(semantic_field(100,0)==10 && semantic_field(100,13)==10);
    /* MENU > SORT > RATING: the native column would repeat the stars. */
    page(100,10);
    /* The heading row is the player's: the band over it names the fields. */
    assert(native_text(0,text)==100 && same(text,"R"));
    assert(native_text(1,text)==13 && same(text,"124.0") && secondary_field==13 && keys);
    /* Tapping the Rating heading preserves that BPM. */
    preserve_field=13;preserve_db=(unsigned)(unsigned long)db;preserve_depth=word((uint8_t *)db+4);
    page(13,10);
    assert(native_text(1,text)==13 && same(text,"124.0"));
    /* Unsorted, the native composite is left to the firmware. */
    preserve_field=0;secondary_field=0;page(13,10);
    assert(native_text(1,text)==13 && same(text,"x"));
    /* Another third column keeps a preserved rating rather than a blank. */
    preserve_field=10;page(100,13);
    assert(native_text(1,text)==10 && text[0]==0x2605 && text[3]==0x2606 && !text[5]);
    return 0;
}
""", [], flags=('-Wno-unused-function','-fno-pie','-no-pie'))

    def test_setting_is_data_and_reaches_the_packaged_module(self):
        self.assertEqual(browse_columns.settings(), {'browse-columns.column': '13'})
        for value in (None, True, 0, 14, '15', '$(id)'):
            with self.assertRaises(LocalizedError): browse_columns.settings(value)
        for value in (7, 10, 11, 13, 15):
            self.assertEqual(browse_columns.settings(value), {'browse-columns.column': str(value)})
        result=SimpleNamespace(output='autoexec.bin',size=1,sha256='x',patches=('browse-columns',))
        bridge=Bridge()
        with tempfile.TemporaryDirectory() as drive:
            with patch('app.ui.bridge.build_module.build_runtime',return_value=result) as writer, patch.object(bridge,'_settle'):
                bridge._build('1.19',['browse-columns'],pathlib.Path('key'),pathlib.Path(drive),None,build.Cancellation(),1,'identical',3,10)
            self.assertEqual(writer.call_args.kwargs['supplied_files'],{})
            self.assertEqual((pathlib.Path(drive)/'RX3_RUNTIME'/'settings.cfg').read_text(),
                             'version = 1\nbrowse-columns.column = 10\n')

    def test_manifest_and_app_offer_the_same_fields(self):
        manifest=json.loads(pathlib.Path('mod/modules/browse-columns/manifest.json').read_text())
        choices=manifest['settings'][0]['choices']
        self.assertEqual({int(value) for value,label in choices},set(browse_columns.FIELDS))
        self.assertIn(['10','RATING'],choices)
        for locale,label in (('en','Rating'),('fr','Note')):
            self.assertEqual(manifest['messages'][locale]['browseColumn.rating'],label)
            # The Toolkit names each choice after its deck text.
            for value,text in choices:
                self.assertIn('browseColumn.'+text.lower(),manifest['messages'][locale])

    def test_row_extension_survives_native_utf16_strings_and_capacity(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
int main(void) {
    uint8_t source[600]={0},dest[600]={0};uint16_t value[128]={0};
    const uint16_t none[]={0},key[]={'D','b','m',0};
    put_half(source,7);put_half(source+20,255);
    for(unsigned i=0;i<255;i++)put_half(source+22+i*2,'a');
    for(unsigned n=0;n<=127;n++) {
        for(unsigned i=0;i<128;i++)value[i]=i<n?'x':0;
        unsigned extra=n>120?120:n;
        unsigned bytes=append(dest,source,value,none,0),length=half(dest+20);
        assert(bytes==532 && length==255 && half(dest)==7);
        for(unsigned i=0;i<length;i++)assert(half(dest+22+i*2)!=0);
        assert(half(dest+22+(length-2)*2)==END);
        assert(half(dest+22+(length-1)*2)==SEP);
        assert(half(dest+22+(length-3)*2)==KEY);
        assert(half(dest+22+(length-extra-4)*2)==SEP);
        /* With a key and a mark: they stand between the value and the end. */
        bytes=append(dest,source,value,key,1);
        assert(bytes==532 && half(dest+20)==255);
        assert(half(dest+22+252*2)==MARK && half(dest+22+251*2)=='m' && half(dest+22+249*2)=='D');
        assert(half(dest+22+248*2)==KEY && half(dest+22+(247-extra)*2)==SEP);
    }
    /* A key as the player names it on its classic setting; one it does not know is empty. */
    uint16_t other[128];
    values_for(0,1,1,15,value,15,other);assert(value[0]=='A' && value[1]=='b' && value[2]=='m' && !value[3]);
    assert(!memcmp(value,other,8));
    values_for(0,1,24,15,value,0,other);assert(value[0]=='E' && !value[1] && !other[0]);
    values_for(0,1,0,15,value,0,other);assert(!value[0]);
    values_for(0,1,NO_KEY,15,value,0,other);assert(!value[0]);
    /* The key column says the same, with the key it was handed. */
    value[0]=0;choice.caption=none;put_half(source+20,1);
    unsigned category=7;column_row(1,source,&category,21,0,value,other,dest);
    assert(half(dest+22+3*2)==KEY && half(dest+22+4*2)=='F' && half(dest+22+5*2)=='#' && half(dest+22+6*2)=='m' && half(dest+22+7*2)==END);
    column_row(1,source,&category,NO_KEY,0,value,other,dest);
    assert(half(dest+22+3*2)==KEY && half(dest+22+4*2)==0x2014 && half(dest+22+5*2)==END);
    put_half(source+20,255);
    /* A surrogate pair is truncated as a unit, never split across columns. */
    put_half(source+22+249*2,0xd83d);put_half(source+22+250*2,0xde00);
    value[0]='x';value[1]=0;append(dest,source,value,none,0);
    assert(half(dest+20)==254 && half(dest+22+248*2)==0x2026);
    assert(!rx3_browse_owned.column(0,0) && !rx3_browse_owned.marker(0,0));
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_preserved_column_keeps_filter_header_and_native_green(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
int main(void){
    uint8_t entry[532]={0},replacement[532]={0};
    const uint16_t artist[]={'A','r','t',0};
    put_half(entry,98);put_half(entry+20,1);put_half(entry+22,'F');
    unsigned category=98;
    assert(replace_row_field(entry,replacement,artist,7,0,&category)==entry);
    assert(category==98 && half(entry+22)=='F');
    category=52;
    assert(replace_row_field(entry,replacement,artist,7,1,&category)==replacement);
    assert(category==52 && half(replacement+20)==3 && half(replacement+22)=='A');
    category=13;replace_row_field(entry,replacement,artist,7,1,&category);
    assert(category==7);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_shared_hook_keeps_the_other_provider_registered(self):
        self.run_units(r'''
static int firmware_guard(const void *a,const void *b,size_t n){(void)a;(void)b;assert(n==8);return 0;}
#define memcmp firmware_guard
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
#undef memcmp
static unsigned installed,detached,released,loads;
static uint8_t left_table[15*LEFT_STEP],right_table[RIGHT_STEP],list_state[8];
static int native_load(unsigned event){loads++;return (int)event;}
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)g;assert((a==ROW_HOOK||a==0x20805cu||a==0x207dd0u||a==0x169b30u||a==0x11d9b0u||a==0x11d83cu||a==0x2596ccu||a==0x104edcu||a==0x171780u||a==0x153530u||a==0x2995c8u||a==0x2955d8u||a==0x29992cu||a==0x29b788u||a==0x134e74u||a==0x10af78u)&&r);h->record=(void *)1;installed++;return a==ROW_HOOK?(void *)1:(void *)native_load;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;detached++;return 1;}
int release_hook(struct installed_hook *h){h->record=0;released++;return 1;}
static void stock_tables(uint8_t *left,uint8_t *right){
    static const uint8_t tracks[]={7,10,14};unsigned icon=1;
    for(unsigned i=0;i<3;i++)put16(left+tracks[i]*LEFT_STEP+24,LEFT_EDGE);
    memcpy(right+4,&icon,4);put16(right+34,RIGHT_TEXT_X);
}
static unsigned category(unsigned a,unsigned g,unsigned b,unsigned c){(void)a;(void)g;(void)b;return c;}
static const unsigned char a=1;
static int add(const struct rx3_browse_column *c){return rx3_browse_owned.column(&a,c);}
static struct rx3_browse_service browse;
static int claim(const struct rx3_screen_client *c){return c==&column_screen;}
static const struct rx3_screen_service screen={.claim=claim};
/* The core's half of a module hook: it keeps the handle. */
static void *module_hook(unsigned long a,const uint8_t g[8],void *r,void **o){
    static struct installed_hook handles[16];static unsigned n;return install_hook(&handles[n++%16u],a,g,r,o);
}
static struct rx3_services services;
/* The runtime's half: the column registers for its module, and hooks go through the core. */
static void bind_module(int (*add)(const struct rx3_browse_column *)){
    browse=rx3_browse;browse.add_column=add;services.browse=&browse;services.screen=&screen;
    services.hook=module_hook;services.stock_code=hook_original_code;rx3_framework=&services;
}
int main(void){
    const unsigned char b=2,other=3;static const uint16_t caption[]={'B','P','M',0};
    const struct rx3_browse_marker mark={category};
    bind_module(add);choice.field=13;choice.caption=caption;choice.x=1079;
    unsigned root=0;root_pointer=&root;browser_state=list_state;
    left_layouts=left_table;right_layout=right_table;stock_tables(left_table,right_table);
    /* Twelve hooks of the module, four of the core's row service. */
    assert(column_start() && rx3_browse_owned.marker(&b,&mark));
    assert(installed==16 && rx3_browse_count() && shown==&choice);
    assert(list_load1(42)==0 && list_load2(42)==0 && loads==0);
    shown=0;assert(list_load1(42)==42 && list_load2(42)==42 && loads==2);shown=&choice;
    assert(!rx3_browse_owned.column(&other,&column_rows) && !rx3_browse_owned.marker(&other,&mark));
    rx3_browse_owned.unregister_owner(&other);assert(column==&column_rows && marker==&mark);
    /* The runtime detaches the module's own hooks; the row service keeps its four for the marker. */
    rx3_browse_owned.unregister_owner(&a);assert(!column && marker==&mark && !detached);
    rx3_browse_owned.unregister_owner(&b);assert(!rx3_browse_count() && detached==4 && released==4);
    assert(rx3_browse_owned.column(&a,&column_rows) && installed==20);
    rx3_browse_owned.unregister_owner(&a);assert(detached==8 && released==8);
    /* The native list's own columns move with the module, and back. */
    for(unsigned i=0;i<3;i++)assert(half(left_table+(unsigned[]){7,10,14}[i]*LEFT_STEP+24)==SECOND_X-10);
    assert(!word(right_table+4) && half(right_table+34)==SECOND_X+COLUMN_INSET);
    column_stop();assert(!shown);
    for(unsigned i=0;i<3;i++)assert(half(left_table+(unsigned[]){7,10,14}[i]*LEFT_STEP+24)==LEFT_EDGE);
    assert(word(right_table+4)==1 && half(right_table+34)==RIGHT_TEXT_X);
    /* Tables that are not the known ones are left alone. */
    put_half(left_table+10*LEFT_STEP+24,840);assert(!set_columns(1));
    assert(half(left_table+7*LEFT_STEP+24)==LEFT_EDGE && word(right_table+4)==1);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_failed_touch_hook_leaves_marker_and_no_partial_column(self):
        self.run_units(r'''
static int firmware_guard(const void *a,const void *b,size_t n){(void)a;(void)b;(void)n;return 0;}
#define memcmp firmware_guard
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
#undef memcmp
static unsigned detached,released;
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)g;(void)r;return a==0x11d83cu?0:(void *)1;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;detached++;return 1;}
int release_hook(struct installed_hook *h){h->record=0;released++;return 1;}
static unsigned category(unsigned a,unsigned g,unsigned b,unsigned c){(void)a;(void)g;(void)b;return c;}
static const unsigned a=1,b=2;
static int add(const struct rx3_browse_column *c){return rx3_browse_owned.column(&b,c);}
static struct rx3_browse_service browse;
static int claim(const struct rx3_screen_client *c){return c==&column_screen;}
static const struct rx3_screen_service screen={.claim=claim};
/* The core's half of a module hook: it keeps the handle. */
static void *module_hook(unsigned long a,const uint8_t g[8],void *r,void **o){
    static struct installed_hook handles[16];static unsigned n;return install_hook(&handles[n++%16u],a,g,r,o);
}
static struct rx3_services services;
/* The runtime's half: the column registers for its module, and hooks go through the core. */
static void bind_module(int (*add)(const struct rx3_browse_column *)){
    browse=rx3_browse;browse.add_column=add;services.browse=&browse;services.screen=&screen;
    services.hook=module_hook;services.stock_code=hook_original_code;rx3_framework=&services;
}
int main(void){
    const uint16_t caption[]={'B',0};
    const struct rx3_browse_marker mark={category};
    bind_module(add);choice.field=13;choice.caption=caption;
    assert(rx3_browse_owned.marker(&a,&mark));
    /* The module refuses before it registers a column; the runtime then
     * removes the hooks it did install. */
    assert(!column_start());
    assert(!column && !shown && marker==&mark && original_rows && original_load[0] && !original_load[1]);
    rx3_browse_owned.unregister_owner(&b);assert(marker==&mark && !detached);
    rx3_browse_owned.unregister_owner(&a);assert(!rx3_browse_count() && detached==4 && released==4);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_failed_sort_hook_rolls_back_without_stopping_key_match(self):
        self.run_units(r'''
static int firmware_guard(const void *a,const void *b,size_t n){(void)a;(void)b;(void)n;return 0;}
#define memcmp firmware_guard
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
#undef memcmp
static unsigned detached,released,fail_at;
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)g;(void)r;if(a==fail_at)return 0;h->record=(void *)1;return (void *)1;}
int hook_is_installed(const struct installed_hook *h){return h->record!=0;}
const uint8_t *hook_original_code(unsigned long a){return (const uint8_t *)a;}
int detach_hook(struct installed_hook *h){(void)h;detached++;return 1;}
int release_hook(struct installed_hook *h){h->record=0;released++;return 1;}
static unsigned category(unsigned a,unsigned g,unsigned b,unsigned c){(void)a;(void)g;(void)b;return c;}
static const unsigned a=1,b=2;
static int add(const struct rx3_browse_column *c){return rx3_browse_owned.column(&b,c);}
static struct rx3_browse_service browse;
static int claim(const struct rx3_screen_client *c){return c==&column_screen;}
static const struct rx3_screen_service screen={.claim=claim};
/* The core's half of a module hook: it keeps the handle. */
static void *module_hook(unsigned long a,const uint8_t g[8],void *r,void **o){
    static struct installed_hook handles[16];static unsigned n;return install_hook(&handles[n++%16u],a,g,r,o);
}
static struct rx3_services services;
/* The runtime's half: the column registers for its module, and hooks go through the core. */
static void bind_module(int (*add)(const struct rx3_browse_column *)){
    browse=rx3_browse;browse.add_column=add;services.browse=&browse;services.screen=&screen;
    services.hook=module_hook;services.stock_code=hook_original_code;rx3_framework=&services;
}
int main(void){
    const uint16_t caption[]={'B',0};
    const struct rx3_browse_marker mark={category};
    bind_module(add);choice.field=13;choice.caption=caption;
    unsigned failures[]={0x104edcu,0x171780u,0x153530u,0x2995c8u,0x2955d8u,0x29992cu};
    for(unsigned i=0;i<sizeof(failures)/sizeof(*failures);i++){
    fail_at=failures[i];detached=released=0;
    assert(rx3_browse_owned.marker(&a,&mark));
    assert(!column_start());
    assert(!column && !shown && marker==&mark && original_rows);
    rx3_browse_owned.unregister_owner(&b);assert(marker==&mark && !detached);
    rx3_browse_owned.unregister_owner(&a);assert(!rx3_browse_count() && detached==4 && released==4);
    }
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_sort_gestures_and_native_request_handoff(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
#include "core/services/rx3_screen.c"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){(void)h;return 0;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static int visible=1,menu=0,requests,commands,forwarded;
static unsigned task_id(void){return 1;}
static unsigned selector,compare_flags,compare_second,compare_third,stock_keys;
static int comparator(void *g,unsigned n,unsigned f,unsigned b,unsigned c){assert(g==(void *)0x032c682cu && n==9);compare_flags=f;compare_second=b;compare_third=c;return 0;}
static void native_keys(unsigned n,unsigned c,int g){assert(n==9 && c==4 && g==0);stock_keys++;}
static int is_visible(void){return visible;}
static int is_menu(void){return menu;}
static int enter(void){commands++;return 1;}
static int request(void *c,unsigned item,unsigned device){(void)c;assert(device==7);requests++;selector=item;return 0;}
static int sorted(void *c,void *r,void *q,int code,const uint16_t *label){(void)c;(void)r;(void)q;assert(code==0xc004 && !label[0]);return 42;}
static int validate(void *c,void *m){(void)c;(void)m;return 1;}
static unsigned forgotten;static void forget(void){forgotten++;}
static int refuse(void *c,unsigned item,unsigned device){(void)c;(void)item;(void)device;return 1;}
static int passthrough(void *c,void *r,void *q){(void)c;(void)r;(void)q;forwarded++;return 9;}
static const struct rx3_services services={.browse=&rx3_browse,.screen=&rx3_screen};
static int held_down;
/* As the core's touch hook asks the screen: a press begins a gesture once. */
static int touch(int x,int y,int pressed){int r=rx3_screen_touch(x,y,pressed,!held_down);held_down=pressed;return r;}
/* The player's state word at +4 is the list's layout; object 64 is its title. */
static uint8_t list_state[8],heading_title[84];
static void *object(void *root,int id){assert(root==(void *)1);return id==64?heading_title:0;}
int main(void){
    const uint16_t label[]={'B',0};rx3_framework=&services;choice.field=13;choice.caption=label;choice.x=1028;
    unsigned root=1;root_pointer=&root;object_by_id=object;browser_state=list_state;list_state[4]=38;
    assert(rx3_screen.claim(&column_screen));
    assert(observed_sort(8)==136 && observed_sort(0x4008)==8 && observed_sort(0xc004)==132 && observed_sort(2)==2);
    native_task=task_id;
    original_sort_keys=native_keys;set_sort_type=comparator;
    sort_keys(9,4,0);assert(stock_keys==1);
    sort_keys(9,0x4004,0);assert(compare_flags==4 && compare_second==1 && compare_third==3);
    task_sort[1]=0xc004;sort_keys(9,4,0);assert(compare_flags==0x84);task_sort[1]=0;
    sort_keys(9,0x4008,0);assert(compare_flags==4);
    sort_keys(9,0xc002,1);assert(compare_flags==0xc2);
    sort_keys(9,0xc001,0);assert(compare_flags==0x81 && compare_second==3 && !compare_third);
    primary_field=4;secondary_field=7;
    shown=&choice;track_list=1;browse_visible=is_visible;track_layout=is_visible;menu_visible=is_menu;post_sort=enter;
    assert(header_at(379,50)==CELL_TRACK && header_at(734,75)==CELL_SECOND);
    assert(header_at(1028,99)==CELL_PICKED && header_at(1189,99)==CELL_KEY);
    assert(!header_at(1200,100) && !header_at(378,75) && !header_at(1200,49));
    /* A playlist that shows its numbers has a column more, its own order. */
    list_state[4]=4;put_half(heading_title+0x18,434);
    assert(header_at(400,75)==CELL_POSITION && header_at(434,75)==CELL_TRACK);
    put_half(heading_title+0x18,379);assert(header_at(400,75)==CELL_TRACK);list_state[4]=38;
    assert(touch(1100,75,1) && !commands);
    assert(touch(1100,75,1) && !commands);
    assert(touch(1100,75,0) && commands==1 && sort_pending==4);
    sort_pending=0;sort_observed=4;
    touch(1100,75,1);touch(1100,75,0);assert(sort_pending==132);
    uint8_t context[0x7000]={0},message[128]={0};unsigned command=0x10fe,magic=0x52583353,device=7;
    memcpy(message+0x24,&command,4);memcpy(message+0x28,&magic,4);memcpy(message+0x68,&device,4);
    native_sort_request=request;original_sort_validate=validate;forget_artworks=forget_previews=forget;
    assert(sort_validate(context,message)==0 && requests==1 && selector==0x7e84);
    /* The covers and the previews go with the rows; a refused sort leaves them. */
    assert(forgotten==2);
    native_sort_request=refuse;assert(!sort_validate(context,message) && !sort_pending && forgotten==2);
    assert(sort_validate(context,message)==1 && forgotten==2);sort_pending=132;
    put_half(message+0x78,selector);
    send_sorted=sorted;original_sort_select=passthrough;
    assert(sort_select(context,0,message)==42 && !sort_pending && context[0x15]==1);
    put_half(message+0x78,3);assert(sort_select(context,0,message)==9 && forwarded==1);
    touch(900,75,1);touch(1100,75,1);touch(900,75,0);assert(!sort_pending);
    assert(!touch(1100,120,1));assert(!touch(1100,75,1));assert(!touch(1100,75,0));assert(!sort_pending);
    visible=0;assert(!touch(1100,75,1));visible=1;menu=1;assert(!touch(1100,75,1));
    menu=0;track_list=0;assert(!touch(1100,75,1));track_list=1;shown=0;assert(!touch(1100,75,1));
    touch(1100,75,0);shown=&choice;choice.field=10;sort_observed=4;
    touch(1100,75,1);touch(1100,75,0);assert(sort_pending==5);
    sort_pending=0;sort_observed=5;
    touch(1100,75,1);touch(1100,75,0);assert(sort_pending==133);
    /* The key has its heading too, whatever the picked field. */
    sort_pending=0;sort_observed=5;
    touch(1200,75,1);touch(1200,75,0);assert(sort_pending==12);
    /* A second touch turns the order round; the playlist's own has only one. */
    sort_pending=0;sort_observed=12;touch(1200,75,1);touch(1200,75,0);assert(sort_pending==140);
    sort_pending=0;list_state[4]=4;put_half(heading_title+0x18,434);
    touch(400,75,1);touch(400,75,0);assert(sort_pending==128);
    sort_pending=0;sort_observed=0;touch(400,75,1);touch(400,75,0);assert(!sort_pending);
    assert(sort_for_field(10)==5 && sort_for_field(7)==2 && sort_for_field(15)==12 && sort_for_field(11)==8 && !sort_for_field(255));
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_previews_come_in_the_colour_of_the_drive(self):
        self.run_units(r'''
static int firmware_guard(const void *a,const void *b,size_t n){(void)a;(void)b;(void)n;return 0;}
#define memcmp firmware_guard
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
#undef memcmp
static unsigned awaited,cancelled,shown_on_line,refused,logged,taken,colour=4;
static uint32_t media[3]={0,2,2};static int no_media;
static const uint32_t *drive(unsigned mode){assert(mode==3);return no_media?0:media;}
static unsigned setting(uint32_t slot,uint32_t kind){assert(slot==2&&kind==2);return colour;}
static void take(const uint32_t *preview){(void)preview;taken++;}
static int cancel(unsigned number,unsigned request){assert(request==0x70c);cancelled=number;return 0;}
/* The player's own half: a cancelled number is forgotten and its reply not read. */
static int deliver(const uint32_t *message){
    if(message[3]==cancelled){cancelled=0;return 0;}
    if(message[2]==0x13d4){shown_on_line++;awaited=0;}
    return 0;
}
static void *hook(unsigned long a,const uint8_t g[8],void *r,void **o){
    (void)g;if(refused)return 0;
    if(a==0x10af78u){assert(r==(void *)preview_register);*o=(void *)take;return r;}
    assert(a==0x134e74u && r==(void *)preview_reply);*o=(void *)deliver;return r;
}
static const uint8_t *code(unsigned long a){return (const uint8_t *)a;}
static void line(const char *text){assert(text);logged++;}
static struct rx3_services services={.hook=hook,.stock_code=code,.log_line=line};
static unsigned reply(unsigned number){
    const uint32_t message[4]={0,0,0x13d4,number};unsigned before=shown_on_line;
    assert(!preview_reply(message) && !cancelled);return shown_on_line-before;
}
static unsigned pictures(uint32_t id,uint32_t blue,uint32_t rgb,uint32_t bands){
    const uint32_t preview[7]={1,0,id,0,blue,rgb,bands};unsigned before=taken;
    preview_register(preview);return taken-before;
}
int main(void){
    browse_media=drive;waveform_colour=setting;
    rx3_framework=&services;preview_awaited=&awaited;cancel_request=cancel;
    install_preview_hooks();assert(original_preview_reply==deliver && original_preview_register==take && !logged);
    awaited=10;assert(reply(10)==1);
    /* The drive's setting came after request 11, and the player asked again:
     * the old reply is not shown, and the player keeps waiting for the new one. */
    awaited=12;assert(!reply(11) && awaited==12 && reply(12)==1);
    /* It has not asked again yet, or the list is gone. */
    assert(!awaited && !reply(13));
    /* The other messages of that sender are the player's business. */
    const uint32_t other[4]={0,0,0x70c,14};awaited=15;assert(!preview_reply(other) && !cancelled && awaited==15);
    /* 3Band in force: a line with the RGB picture alone, or none, is asked again. */
    assert(pictures(1,0,0,9) && !pictures(2,9,9,0) && pictures(2,0,0,9) && !pictures(3,0,0,0) && pictures(3,0,0,9));
    /* An old analysis has no 3Band: the third time the player shows what there is,
     * and the next track starts from the beginning. */
    assert(!pictures(4,9,9,0) && !pictures(4,9,9,0) && pictures(4,9,9,0));
    assert(!pictures(5,9,9,0) && !pictures(6,9,9,0) && !pictures(6,9,9,0) && pictures(6,9,9,0) && !pictures(4,9,9,0));
    /* The other colours, and a list that is not of a drive. */
    colour=3;assert(pictures(7,9,9,0) && !pictures(7,0,0,9));
    colour=1;assert(pictures(8,9,0,0) && pictures(8,0,0,0));
    colour=4;no_media=1;assert(pictures(9,9,9,0));
    /* A hook the core refuses leaves the previews to the player. */
    refused=1;install_preview_hooks();assert(logged==1 && !column_callbacks);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_an_export_without_a_second_field_gets_the_artist(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){(void)h;return 0;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static unsigned named;
static unsigned native(unsigned drive){(void)drive;return named;}
int main(void){
    original_beside_title=native;shown=&choice;
    assert(beside_title(2)==2 && beside_title(3)==2);
    /* What rekordbox set stays, and so does every other source. */
    named=13;assert(beside_title(2)==13);
    named=0;assert(!beside_title(0) && !beside_title(1) && !beside_title(4));
    /* A stopped module leaves the list as the player has it. */
    shown=0;assert(!beside_title(2) && !column_callbacks);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_native_scroll_resets_at_end_and_reuses_native_timers(self):
        self.run_units(r'''
#include "core/services/rx3_browse.c"
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
void *install_hook(struct installed_hook *h,unsigned long a,const uint8_t g[8],void *r,void **o){(void)o;(void)h;(void)a;(void)g;(void)r;return 0;}
int hook_is_installed(const struct installed_hook *h){(void)h;return 0;}
int detach_hook(struct installed_hook *h){(void)h;return 1;}
int release_hook(struct installed_hook *h){(void)h;return 1;}
static unsigned timer_delay,timer_calls,steps,showed;
static uint8_t states[512],strings[0x4000],ids[512],glyph[84];
static int layout(void){return 1;}
static void *object(void *root,int id){assert(root==(void *)1 && id==9);return glyph;}
static void kill(unsigned w,unsigned id){assert(w==0x82a && id==4);}
static void timer(unsigned w,unsigned id,unsigned delay){assert(w==0x82a && id==4);timer_delay=delay;timer_calls++;}
static void prepare(unsigned lane,unsigned row){
    assert(lane==1 && !row && half(glyph+0x1c)==1028-8);
    const uint16_t *s=(void *)(strings+0x1ce4+0x238);assert(s[0]=='L' && s[1]=='o' && !s[4]);
    put_word(states+0x74+0x38,4);
}
static void start(const uint16_t *s,void *g,unsigned lane){assert(s==scroll_text[1] && g==glyph && lane==1);}
static void show(void *g,unsigned value){assert(g==glyph && value==1);showed++;}
static void run(unsigned lane){assert(lane==1);uint8_t *s=states+0x74;int x=(int)word(s+0x58)-3;put_word(s+0x58,(unsigned)x);assert(x>=-134);assert(word(s+0x48)==234);steps++;}
int main(void){
    static const struct rx3_services services={.browse=&rx3_browse};rx3_framework=&services;
    const uint16_t caption[]={'B',0};choice.field=13;choice.caption=caption;choice.x=1028;shown=&choice;
    scroll_state=states;scroll_strings=strings;scroll_ids=ids;track_layout=layout;
    unsigned root=1;root_pointer=&root;object_by_id=object;put_half(ids+0x118,9);put_half(glyph+0x1c,1020);
    const uint16_t full[]={'L','o','n','g',SEP,1,'1','2','8',END,SEP,0};
    memcpy(strings+0x1ce4+0x238,full,sizeof(full));
    original_scroll_prepare=prepare;original_scroll_start=start;original_scroll_run=run;
    scroll_kill=kill;scroll_timer=timer;scroll_show=show;
    scroll_prepare(1,0);assert(scroll_owned[1] && timer_delay==2000 && timer_calls==1);
    assert(!memcmp(strings+0x1ce4+0x238,full,sizeof(full)) && half(glyph+0x1c)==1020);
    put_word(states+0x74+0x10,4);
    scroll_start(scroll_text[1],glyph,1);assert(showed==1 && timer_delay==60);
    uint8_t *s=states+0x74;put_word(s+0x24,1);put_word(s+0x48,110);put_word(s+0x2c,100);put_word(s+0x10,4);
    put_word(s+0x58,(unsigned)-129);
    scroll_run(1);assert((int)word(s+0x58)==-132 && !scroll_phase[1]);
    scroll_run(1);assert((int)word(s+0x58)==-134 && scroll_phase[1]==1);
    scroll_run(1);assert(!word(s+0x58) && scroll_phase[1]==2 && timer_delay==2000);
    scroll_run(1);assert((int)word(s+0x58)==-3 && !scroll_phase[1] && timer_delay==60);
    for(unsigned i=0;i<100;i++)scroll_run(1);
    assert(steps==104 && timer_calls>=6 && word(s+0x48)==110);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_a_played_track_takes_the_green_of_a_loaded_one(self):
        self.run_units(r'''
#include "browse-columns/rx3_browse_played.h"
static uint32_t inks[30*8];
static unsigned writes,refused=~0u,painted,said;
static int write_guarded(unsigned long a,const void *e,const void *r,unsigned n){
    assert(a>=(unsigned long)inks && a+n<=(unsigned long)(inks+30*8) && n==8);
    if(writes++==refused || memcmp((void *)a,e,n))return 0;
    memcpy((void *)a,r,n);return 1;
}
static uint8_t shown[0xa00];
/* No picture twice, and never a bright one in the place of another. */
static int alias(unsigned first,unsigned from,unsigned count){
    assert(first>=0x860 && from>first && from+count<=0x9e9);
    for(unsigned i=0;i<count;i++){assert(!(shown[first+i]&1) && !(shown[from+i]&2));shown[first+i]|=1;shown[from+i]|=2;}
    painted++;return 1;
}
static void log_line(const char *text){(void)text;said++;}
static const struct rx3_image_service images={.alias=alias};
static const struct rx3_services services={.images=&images,.write_guarded=write_guarded,.log_line=log_line};
static void stock(void){
    for(unsigned i=0;i<30*8;i++)inks[i]=0x01000000u+i;
    for(unsigned at=0;at<3;at++)for(unsigned w=0;w<4;w++)inks[(at?24+at:3)*8+w]=w?0x298d32:0;
}
int main(void){
    uint32_t before[30*8];
    rx3_framework=&services;ink_table=inks;stock();memcpy(before,inks,sizeof(inks));
    played_look_install();
    assert(played_rows_set==7 && painted==14 && !said);
    unsigned dull=0,bright=0;
    for(unsigned i=0;i<sizeof(shown);i++){dull+=shown[i]==1;bright+=shown[i]==2;assert(shown[i]<3);}
    assert(dull==60 && bright==60);
    for(unsigned i=0;i<30;i++){
        int own=i==3||i==25||i==26;
        /* The strongest shade is the loaded green; the light words stay, and every other style. */
        assert(own?inks[i*8+3]==0xff00 && inks[i*8]==0:!memcmp(inks+i*8,before+i*8,32));
        assert(!memcmp(inks+i*8+4,before+i*8+4,16));
    }
    played_look_remove();assert(!memcmp(inks,before,sizeof(inks)));
    /* A half that cannot be written takes the other back with it. */
    memset(shown,0,sizeof(shown));writes=0;refused=1;played_look_install();
    assert(played_rows_set==6 && said==1 && !memcmp(inks+24,before+24,32));
    refused=~0u;played_look_remove();assert(!memcmp(inks,before,sizeof(inks)));
    /* Another table than the one expected is left alone. */
    memset(shown,0,sizeof(shown));inks[25*8+2]=1;played_look_install();assert(played_rows_set==5 && inks[25*8+1]==0x298d32 && said==2);
    return 0;
}
''', [], flags=('-Wno-unused-function',))

    def test_feature_owns_only_the_selected_field(self):
        self.run_units(r'''
static int firmware_guard(const void *a,const void *b,size_t n){(void)a;(void)b;(void)n;return 0;}
#define memcmp firmware_guard
#include "browse-columns/rx3_browse_columns_module.c"
#undef memcmp
static unsigned expected,registered;
static int add(const struct rx3_browse_column *c){assert(c==&column_rows && choice.caption && choice.field==expected);
assert(expected==15?choice.x==KEY_X:choice.x>SECOND_X && choice.x<KEY_X);
if(expected==10){const uint16_t rating[]={'R','a','t','i','n','g',0};assert(!memcmp(choice.caption,rating,sizeof(rating)));}registered++;return 1;}
static void *hook(unsigned long a,const uint8_t g[8],void *r,void **o){(void)a;(void)g;(void)r;(void)o;return (void *)1;}
static const uint8_t *stock(unsigned long a){static const uint8_t code[8];(void)a;return code;}
static int claim(const struct rx3_screen_client *c){return c==&column_screen;}
static const struct rx3_browse_service browse={.add_column=add};
static const struct rx3_screen_service screen={.claim=claim};
static uint8_t left_table[15*LEFT_STEP],right_table[RIGHT_STEP],list_state[8];
static const char *chosen;
static const char *value(const char *key){assert(!strcmp(key,"browse-columns.column"));return chosen;}
static const struct rx3_settings_service settings={value};
static const struct rx3_services api={.browse=&browse,.settings=&settings,.hook=hook,.stock_code=stock,.screen=&screen};
int main(void){
    const char *choices[]={"13","15","7","11","10","14","15junk",0};unsigned fields[]={13,15,7,11,10,13,13,13};
    static const uint8_t tracks[]={7,10,14};unsigned icon=1,root=0;
    for(unsigned i=0;i<3;i++)put16(left_table+tracks[i]*LEFT_STEP+24,LEFT_EDGE);
    memcpy(right_table+4,&icon,4);put16(right_table+34,RIGHT_TEXT_X);
    root_pointer=&root;browser_state=list_state;left_layouts=left_table;right_layout=right_table;
    for(unsigned i=0;i<8;i++) {
        chosen=choices[i];expected=fields[i];
        assert((*rx3_browse_columns_module.services=&api,rx3_browse_columns_module.start()) && shown==&choice);
        rx3_browse_columns_module.stop();assert(!shown);
    }
    assert(registered==8);return 0;
}
''', [], flags=('-Wno-unused-function',))
