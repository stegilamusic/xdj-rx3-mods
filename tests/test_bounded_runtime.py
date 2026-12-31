# SPDX-License-Identifier: MPL-2.0
"""Bounded background work and render-thread publication, without firmware calls."""
from pathlib import Path
import unittest
from tests import test_framework as harness
from tests.test_runtime_transitions import function

MODULES = Path(__file__).resolve().parents[1] / 'mod/modules'

THEME = r'''
#include "core/api/rx3_module_api.h"
#include "theme-white/rx3_theme_decl.h"
#include "theme-white/rx3_theme_pixels.h"
static int theme_enabled=1,light_selected,theme_player_drew;
static unsigned long theme_memory_kb;
static uint8_t storage[THEME_ARENA_BYTES];
static uint8_t *theme_arena;
static size_t theme_arena_used;
static unsigned allocations,observations,reads,allocation_failure,published;
static unsigned long available;
static uint64_t clock_us;
static uint64_t monotonic_enough_us(void){return clock_us;}
static unsigned long memory_available_kb(void){observations++;return available;}
/* The image service as the module sees it: the player's own pictures, and the
   pixels the light table shows for each. */
enum { WIDE=128 };
static uint16_t stock[8][32768];
static struct rx3_native_image native[STOCK_IMAGE_COUNT];
static const uint16_t *shown[STOCK_IMAGE_COUNT];
static int light_active(void){return light_selected;}
static int ready=1;
static int variants_ready(void){return ready;}
static int native_image(unsigned id,struct rx3_native_image *out){
 if(id>=STOCK_IMAGE_COUNT || !native[id].pixels)return 0;
 *out=native[id];return 1;
}
static int publish_variant(unsigned id,const uint16_t *pixels){assert(id<STOCK_IMAGE_COUNT);shown[id]=pixels;published++;return 1;}
static const struct rx3_image_service images={.light_active=light_active,
 .variants_ready=variants_ready,.native_image=native_image,.publish_variant=publish_variant};
static int mock_reserve(const void *o, unsigned long bytes, unsigned long floor_kb) {
    (void)o; unsigned long kb = bytes / 1024u + (bytes % 1024u != 0u), have = available;
    return !floor_kb || (have > floor_kb && have - floor_kb >= kb);
}
static void mock_move(const void *o, unsigned long b) { (void)o; (void)b; }
static unsigned long mock_held(void) { return 0; }
static const struct rx3_memory_service memory_mock={mock_reserve,mock_move,mock_move,mock_move,memory_available_kb,mock_held};
static const struct rx3_services services={.images=&images,.memory=&memory_mock};
static const struct rx3_services *rx3_framework=&services;
static int theme_light_active(void){return rx3_framework->images->light_active();}
static void *test_map(void *a,size_t n,int p,int f,int d,off_t o){
 (void)a;(void)p;(void)f;(void)d;(void)o;assert(n==sizeof(storage));allocations++;return allocation_failure?MAP_FAILED:storage;
}
/* One picture read is one conversion. */
static void counted_begin(struct theme_picture *p,const uint16_t *from,unsigned w,unsigned h){reads++;theme_read_begin(p,from,w,h);}
#define mmap test_map
#define theme_read_begin counted_begin
#include "theme-white/rx3_theme_conversion.h"
#undef theme_read_begin
/* What the pure rule makes of one picture. */
static uint16_t expected[32768];
static const uint16_t *whole(const uint16_t *from,unsigned width,unsigned height){
 static struct theme_picture p;theme_read_begin(&p,from,width,height);
 for(unsigned y=0;y<height;y++)theme_read_row(&p,y);
 theme_read_end(&p);
 for(unsigned y=0;y<height;y++)theme_light_row(&p,y,expected+y*width);
 return expected;
}
static void picture(unsigned id,unsigned sheet,unsigned rows){
 native[id]=(struct rx3_native_image){.pixels=stock[sheet],.width=WIDE,.height=(uint16_t)rows,.format=1u};
}
static void sheets(void){for(unsigned n=0;n<8;n++)for(unsigned i=0;i<32768;i++)stock[n][i]=(uint16_t)(i*(n*2+31u));}
static void arena(void){available=THEME_ARENA_FLOOR_KB+1024;clock_us+=250000;theme_prepare_arena();assert(theme_arena);}
static int right(unsigned id){return !memcmp(shown[id],whole(native[id].pixels,WIDE,native[id].height),native[id].height*WIDE*2u);}
'''


class BoundedRuntimeTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_what_the_dark_screen_draws_is_converted_ahead_of_the_switch(self):
        self.run_units(THEME + r'''
int main(void){
 sheets();picture(5,0,64);picture(700,1,64);picture(701,2,200);
 /* In the dark a draw costs a mark, and nothing is shown differently. */
 theme_picture_drawn(5);theme_picture_drawn(700);theme_picture_drawn(5);
 assert(theme_player_drew && !reads && !published && !allocations);
 /* No room yet: the worker waits, and what it is to do is not forgotten. */
 assert(!theme_convert_ahead());
 arena();
 assert(theme_convert_ahead() && theme_convert_ahead() && !theme_convert_ahead());
 assert(reads==2 && !published && theme_arena_used==2u*64u*WIDE*2u);
 /* The switch finds the copies made: the draw only shows them, once. */
 light_selected=1;theme_picture_drawn(5);theme_picture_drawn(700);
 assert(reads==2 && published==2 && right(5) && right(700));
 theme_picture_drawn(5);theme_picture_drawn(700);assert(reads==2 && published==2);
 /* One nobody has drawn before is converted whole, before it is drawn. */
 theme_picture_drawn(701);assert(reads==3 && right(701));
 return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_a_picture_is_never_drawn_unconverted_for_want_of_memory(self):
        self.run_units(THEME + r'''
int main(void){
 sheets();light_selected=1;picture(1,0,100);picture(2,1,100);picture(3,2,60);
 /* No arena: one buffer, taken by each picture in turn. The one that leaves it
    goes back to its own pixels, never to those of another. */
 theme_picture_drawn(1);assert(shown[1]==theme_spare && right(1) && reads==1);
 theme_picture_drawn(1);assert(reads==1);
 theme_picture_drawn(2);assert(shown[2]==theme_spare && right(2) && shown[1]==stock[0]);
 theme_picture_drawn(1);assert(shown[1]==theme_spare && right(1) && shown[2]==stock[1] && reads==3);
 /* Room at last: a copy of its own, and the buffer belongs to nobody. */
 arena();theme_picture_drawn(1);
 assert(shown[1]!=theme_spare && right(1) && theme_spare_image==STOCK_IMAGE_COUNT);
 theme_picture_drawn(2);assert(shown[2]!=theme_spare && right(2) && right(1));
 unsigned done=reads;theme_picture_drawn(1);theme_picture_drawn(2);assert(reads==done);
 /* Under the reserve nothing is added, and a full arena is not overrun. */
 available=THEME_CONVERT_RESERVE_KB-1u;clock_us+=250000;theme_prepare_arena();
 theme_picture_drawn(3);assert(shown[3]==theme_spare && right(3));
 available=THEME_ARENA_FLOOR_KB;clock_us+=250000;theme_prepare_arena();
 theme_arena_used=THEME_ARENA_BYTES-60u*WIDE*2u+4u;
 picture(4,3,60);theme_picture_drawn(4);assert(shown[4]==theme_spare && shown[3]==stock[2] && right(4));
 theme_arena_used=THEME_ARENA_BYTES-60u*WIDE*2u;
 theme_picture_drawn(3);assert(shown[3]==(const void *)(storage+theme_arena_used-60u*WIDE*2u) && right(3));
 assert(theme_arena_used==THEME_ARENA_BYTES && allocations==1);
 /* Larger than the buffer, and no room: the player's own, and no overrun. */
 native[6]=native[4];native[6].width=1280;native[6].height=661;
 theme_picture_drawn(6);assert(!shown[6]);
 return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_only_the_players_own_direct_colour_pictures_are_converted(self):
        self.run_units(THEME + r'''
int main(void){
 sheets();arena();light_selected=1;
 picture(1,0,10);native[1].paletted=1;picture(2,1,10);native[2].format=5;picture(3,2,10);native[3].width=0;
 picture(4,3,10);native[4].format=2;
 for(unsigned id=1;id<4;id++){theme_picture_drawn(id);assert(!shown[id]);}
 /* Neither one the core has put its own in the place of, nor one past the end. */
 theme_picture_drawn(9);assert(!shown[9]);theme_picture_drawn(STOCK_IMAGE_COUNT);theme_picture_drawn(0xffffffffu);
 assert(!reads && !published);
 theme_picture_drawn(4);assert(reads==1 && right(4));
 /* Before the tables are there nothing is asked of them, and nothing is settled. */
 picture(5,4,10);ready=0;theme_picture_drawn(5);assert(!shown[5]);
 ready=1;theme_picture_drawn(5);assert(right(5));
 return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_the_disc_in_the_place_of_a_cover_is_converted_before_anyone_asks(self):
        self.run_units(THEME + r'''
int main(void){
 /* The player draws it where no draw is seen: in its three sizes, it is ready
    in the light table before the first switch, and shown nowhere else. */
 sheets();picture(0x994,0,40);picture(0xada,1,40);picture(0xbc6,2,40);
 theme_want_discs();theme_show_discs();assert(!published && !reads);
 arena();while(theme_convert_ahead()){}
 assert(reads==3 && !published);
 theme_show_discs();assert(published==3 && right(0x994) && right(0xada) && right(0xbc6));
 theme_show_discs();assert(published==3 && reads==3);
 return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_stems_read_and_crc_stop_between_chunks(self):
        self.run_units(r'''
static unsigned reads,cancel_after,checks,cancel_now;
static ssize_t source_read(int fd,void *p,size_t n){
 (void)fd;assert(n<=65536u);reads++;memset(p,0,n);if(reads==cancel_after)cancel_now=1;return n;
}
#define read source_read
#include "stems/rx3_stems_io.h"
static int cancelled(const void *context){(void)context;checks++;return cancel_now;}
''' + function(MODULES/'stems/rx3_stems_package.h','package_crc') + r'''
static unsigned crc_checks;
static int crc_cancelled(const void *context){(void)context;return ++crc_checks==3;}
int main(void){
 uint8_t data[STEMS_IO_CHUNK*3]={0};const struct stems_io io={cancelled,0};
 cancel_now=1;assert(stems_read(1,data,sizeof(data),&io) && !reads);
 cancel_now=0;cancel_after=1;assert(stems_read(1,data,sizeof(data),&io) && reads==1);
 cancel_now=0;cancel_after=0;reads=0;assert(!stems_read(1,data,sizeof(data),&io) && reads==3);
 uint32_t crc=123;assert(package_crc((const uint8_t *)"123456789",9,0,&crc) && crc==0xcbf43926u);
 const struct stems_io crc_io={crc_cancelled,0};crc=123;
 assert(!package_crc(data,sizeof(data),&crc_io,&crc) && crc_checks==3 && crc==123);
 return 0;
}
''', [])

    def test_request_generation_cancels_even_when_reader_is_reused(self):
        self.run_units(r'''
#include "stems/rx3_stems_decl.h"
/* The shared loader answers whether this module's release has begun. */
static unsigned loader_stopping;
static int stems_loader_stopping(void){return loader_stopping;}
''' + function(MODULES/'stems/rx3_stems_loader.h','stems_request_cancelled') + r'''
int main(void){
 struct stems_deck_context context={0};context.generation=7;context.reader=&context;
 struct stems_load_request request={.context=&context,.reader=&context,.generation=7};
 assert(!stems_request_cancelled(&request));
 __atomic_add_fetch(&context.generation,1u,__ATOMIC_SEQ_CST);
 assert(stems_request_cancelled(&request));
 request.generation=8;assert(!stems_request_cancelled(&request));
 loader_stopping=1;assert(stems_request_cancelled(&request));return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_the_arena_is_looked_for_four_times_a_second_and_mapped_once(self):
        self.run_units(THEME + r'''
int main(void){
 sheets();
 /* Before the tables, and between two looks, /proc is left alone. */
 ready=0;clock_us=1000000;theme_prepare_arena();assert(!observations);
 ready=1;theme_prepare_arena();assert(observations==1 && !allocations);
 available=THEME_ARENA_FLOOR_KB+1024;clock_us+=249999;theme_prepare_arena();assert(observations==1);
 allocation_failure=1;clock_us+=1;theme_prepare_arena();assert(allocations==1 && !theme_arena);
 allocation_failure=0;clock_us+=250000;theme_prepare_arena();assert(allocations==2 && theme_arena==storage);
 clock_us+=250000;theme_prepare_arena();assert(allocations==2 && observations==4);
 return 0;
}
''', [], ['-Wno-unused-function', '-Wno-unused-variable'])

    def test_both_threads_on_one_picture_agree_on_one_copy(self):
        self.run_units(THEME + r'''
static unsigned round_now,round_done;
static void *ahead(void *unused){
 (void)unused;
 for(unsigned seen=0;seen<400;){
  unsigned now=__atomic_load_n(&round_now,__ATOMIC_ACQUIRE);
  if(now==seen)continue;
  seen=now;while(theme_convert_ahead()){}
  __atomic_store_n(&round_done,seen,__ATOMIC_RELEASE);
 }
 return 0;
}
int main(void){
 sheets();arena();
 for(unsigned id=0;id<400;id++)picture(id,id%8,8);
 pthread_t worker;assert(!pthread_create(&worker,0,ahead,0));
 for(unsigned id=0;id<400;id++){
  /* Drawn in the dark, switched, drawn in the light: the worker anywhere. */
  light_selected=0;theme_picture_drawn(id);
  __atomic_store_n(&round_now,id+1,__ATOMIC_RELEASE);
  for(volatile unsigned wait=0;wait<id*20u;wait++){}
  light_selected=1;theme_picture_drawn(id);
  assert(shown[id]==theme_copies[id] && right(id));
  while(__atomic_load_n(&round_done,__ATOMIC_ACQUIRE)!=id+1){}
  assert(shown[id]==theme_copies[id] && right(id));
 }
 assert(!pthread_join(worker,0) && theme_arena_used<=2u*400u*8u*WIDE*2u);
 return 0;
}
''', [], ['-pthread', '-Wno-unused-function', '-Wno-unused-variable'])
