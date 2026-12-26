/* SPDX-License-Identifier: MPL-2.0 */
#ifndef RX3_STEMS_AUDIO_H
#define RX3_STEMS_AUDIO_H
#include "../core/api/rx3_dsp.h"
#include "../core/api/rx3_audio_api.h"

static unsigned int stems_available(const struct stems_deck_context *context)
{
    return (__atomic_load_n(&context->selection, __ATOMIC_SEQ_CST) >> 4u) & 7u;
}

static void stems_set_mask(struct stems_deck_context *context, unsigned int mask)
{
    uint32_t levels=0;
    for(unsigned int i=0;i<4u;i++)
        if(mask & (1u<<i)) levels |= 100u << (i*7u);
    __atomic_store_n(&context->levels, levels, __ATOMIC_SEQ_CST);
}
static unsigned int stems_selected(const struct stems_deck_context *context)
{
    uint32_t levels=__atomic_load_n(&context->levels, __ATOMIC_SEQ_CST);
    unsigned int selected=0;
    for(unsigned int i=0;i<4u;i++) if((levels>>(i*7u))&127u) selected |= 1u<<i;
    return selected & stems_available(context);
}
static unsigned int stems_level(const struct stems_deck_context *context, unsigned int bit)
{
    uint32_t levels=__atomic_load_n(&context->levels, __ATOMIC_SEQ_CST);
    for(unsigned int i=0;i<4u;i++) if(bit==(1u<<i)) return (levels>>(i*7u))&127u;
    return 0;
}
/* Both physical pads and touch clients edit this same atomic word. */
static void stems_change_levels(struct stems_deck_context *context, unsigned int bits,
                               unsigned int value, int toggle)
{
    bits &= stems_available(context);
    if(!bits) return;
    if(value>100u) value=100u;
    uint32_t old=__atomic_load_n(&context->levels, __ATOMIC_SEQ_CST);
    for(;;) {
        uint32_t next=old;
        for(unsigned int i=0;i<4u;i++) if(bits & (1u<<i)) {
            unsigned int shift=i*7u;
            unsigned int level=toggle ? (((old>>shift)&127u) ? 0u : 100u) : value;
            next=(next & ~(127u<<shift)) | (level<<shift);
        }
        if(__atomic_compare_exchange_n(&context->levels,&old,next,0,
                                      __ATOMIC_SEQ_CST,__ATOMIC_SEQ_CST)) return;
    }
}
static void stems_toggle(struct stems_deck_context *context, unsigned int bits)
{
    stems_change_levels(context,bits,0,1);
}
static void stems_set_level(struct stems_deck_context *context, unsigned int bit,
                           unsigned int value)
{
    stems_change_levels(context,bit,value,0);
}

static void stems_reset_mix(struct stems_deck_context *context)
{
    for (unsigned int i = 0; i < 4u; i++)
        context->gain[i] = context->from[i] = context->target[i] = 1.0f;
    context->transition_cursor = 256u;
    context->kept.levels = STEMS_KEPT_NONE;
    stems_set_mask(context, context->selection & 15u);
    /* The loader drained the audio thread, so nothing of the last track rings on. */
    __atomic_store_n(&context->echo_request, 0u, __ATOMIC_SEQ_CST);
    for (unsigned int i = 0; i < 3u; i++)
        __atomic_store_n(&context->echo[i].frames, 0u, __ATOMIC_SEQ_CST);
    context->echo_valid = 0;
}

/* Two stereo frames, worked on together. The compiler makes this NEON on the
   player and the host's own vectors in the tests. */
typedef float stems_floats __attribute__((vector_size(16)));
typedef long long stems_pairs __attribute__((vector_size(16)));
typedef int16_t stems_shorts __attribute__((vector_size(8)));
#define STEMS_VECTOR_FRAMES 2u

static void stems_kept_prepare(struct stems_deck_context *context, uint32_t levels)
{
    struct stems_kept *kept = &context->kept;
    kept->levels = levels;
    kept->residual = context->gain[0];
    kept->parts = 0;
    kept->origin = kept->from = kept->to = 0;
    for (unsigned int j = 0; j < context->payload_count; j++) {
        const struct stem_payload *part = &context->payloads[j];
        float factor = (context->gain[j + 1u] - context->gain[0]) * (1.0f / 32768.0f);
        if (part->format == FORMAT_S16_GAIN) factor *= part->pcm_gain;
        if (factor == 0.0f) continue;
        kept->pcm[kept->parts] = (const Short2 *)part->data;
        kept->factor[kept->parts++] = factor;
    }
    kept->idle = !kept->parts && kept->residual == 1.0f;
}

/* Works out the frames from one to another, as the player has just read them. */
static void stems_kept_mix(struct stems_kept *kept, int from, int to, const struct rx3_stereo *read)
{
    float (*played)[2] = kept->played + (from - kept->origin);
    float (*mixed)[2] = kept->mixed + (from - kept->origin);
    float residual = kept->residual;
    unsigned int i = 0, frames = (unsigned int)(to - from);
    for (; i + STEMS_VECTOR_FRAMES <= frames; i += STEMS_VECTOR_FRAMES) {
        stems_floats in, out;
        __builtin_memcpy(&in, read + i, sizeof(in));
        /* A frame of silence stays silent: 0 or -0 on both sides. */
        stems_pairs sounding = ((stems_pairs)in & 0x7fffffff7fffffffLL) != 0;
        out = residual == 1.0f ? in : in * residual;
        for (unsigned int j = 0; j < kept->parts; j++) {
            stems_shorts samples;
            __builtin_memcpy(&samples, kept->pcm[j] + from + i, sizeof(samples));
            out += __builtin_convertvector(samples, stems_floats) * kept->factor[j];
        }
        out = (stems_floats)((stems_pairs)out & sounding);
        __builtin_memcpy(played + i, &in, sizeof(in));
        __builtin_memcpy(mixed + i, &out, sizeof(out));
    }
    for (; i < frames; i++) {
        float left = read[i].left, right = read[i].right;
        played[i][0] = left;
        played[i][1] = right;
        if (left != 0.0f || right != 0.0f) {
            left *= residual;
            right *= residual;
            for (unsigned int j = 0; j < kept->parts; j++) {
                const Short2 *pcm = kept->pcm[j] + from + i;
                left += (float)pcm->left * kept->factor[j];
                right += (float)pcm->right * kept->factor[j];
            }
        }
        mixed[i][0] = left;
        mixed[i][1] = right;
    }
}

/* Whether the player still reads the same there: a track fills in as it loads. */
static int stems_kept_same(const float (*played)[2], const struct rx3_stereo *read, unsigned int frames)
{
    stems_pairs differ = {0};
    unsigned int i = 0;
    for (; i + STEMS_VECTOR_FRAMES <= frames; i += STEMS_VECTOR_FRAMES) {
        stems_pairs a, b;
        __builtin_memcpy(&a, played + i, sizeof(a));
        __builtin_memcpy(&b, read + i, sizeof(b));
        differ |= a ^ b;
    }
    if (i < frames) {
        long long a, b;
        __builtin_memcpy(&a, played + i, sizeof(a));
        __builtin_memcpy(&b, read + i, sizeof(b));
        differ[0] |= a ^ b;
    }
    return !(differ[0] | differ[1]);
}

/* Reading may go either way. A jump, or a track that reads differently, starts
   afresh with as much room before it as after it. */
static void stems_mix_steady(struct stems_kept *kept, int index,
                             struct rx3_stereo *output, unsigned int frames)
{
    if (kept->idle) return;
    while (frames) {
        unsigned int window = frames < STEMS_KEPT_WINDOW ? frames : STEMS_KEPT_WINDOW, i = 0;
        int end = index + (int)window;
        int from = index > kept->from ? index : kept->from, to = end < kept->to ? end : kept->to;
        if (from > to || index < kept->origin || end - kept->origin > (int)STEMS_KEPT_FRAMES ||
            !stems_kept_same((const float (*)[2])(kept->played + (from - kept->origin)),
                             output + (from - index), (unsigned int)(to - from))) {
            kept->origin = index - (int)(STEMS_KEPT_FRAMES / 2u);
            kept->from = kept->to = index;
        }
        if (index < kept->from) {
            stems_kept_mix(kept, index, kept->from, output);
            kept->from = index;
        }
        if (end > kept->to) {
            stems_kept_mix(kept, kept->to, end, output + (kept->to - index));
            kept->to = end;
        }
        const float (*mixed)[2] = (const float (*)[2])(kept->mixed + (index - kept->origin));
        for (; i + STEMS_VECTOR_FRAMES <= window; i += STEMS_VECTOR_FRAMES)
            __builtin_memcpy(output + i, mixed + i, STEMS_VECTOR_FRAMES * sizeof(*output));
        if (i < window) __builtin_memcpy(output + i, mixed + i, sizeof(*output));
        index += (int)window;
        output += window;
        frames -= window;
    }
}

static void stems_mix(struct stems_deck_context *context, int position,
                        struct rx3_stereo *output, unsigned int frames)
{
#ifdef RX3_OVERCUE_PROTOTYPE
    if(context->overcue) {
        if(position>=0)rx3_overcue_render((unsigned int)(context-stems_decks),
            (unsigned int)position,output,frames,stems_selected(context));
        return;
    }
#endif
    unsigned int count = context->payload_count;
    if (!output || !frames || !count || count > 3u || !context->payloads[0].data) return;
    uint32_t levels = __atomic_load_n(&context->levels, __ATOMIC_SEQ_CST);
    if (levels != context->kept.levels) {
        float target[4];
        int changed = 0;
        for (unsigned int i = 0; i <= count; i++) {
            /* Legacy bass payloads remain part of INST. */
            target[i] = (float)((levels >> ((i == 3u ? 0u : i) * 7u)) & 127u) * 0.01f;
            if (target[i] != context->target[i]) changed = 1;
        }
        if (changed) {
            for (unsigned int i = 0; i <= count; i++) {
                context->from[i] = context->gain[i];
                context->target[i] = target[i];
            }
            context->transition_cursor = 0u;
            context->kept.levels = STEMS_KEPT_NONE;
        } else if (context->transition_cursor >= 256u) {
            for (unsigned int i = 0; i <= count; i++) context->gain[i] = target[i];
            stems_kept_prepare(context, levels);
        }
    } else if (context->kept.idle) return;
    uint64_t limit = context->payloads[0].frames;
    for (unsigned int i = 1; i < count; i++)
        if (context->payloads[i].frames < limit) limit = context->payloads[i].frames;
    if (limit > 0x7fffffffu) limit = 0x7fffffffu;
    /* The frames of this block that the parts cover. */
    long long from = position < 0 ? -(long long)position : 0, to = (long long)limit - position;
    if (to > (long long)frames) to = frames;
    if (from >= to) return;
    unsigned int i = (unsigned int)from, end = (unsigned int)to;
    for (; i < end && context->transition_cursor < 256u; i++) {
        unsigned int index = (unsigned int)(position + (int)i);
        if (output[i].left == 0.0f && output[i].right == 0.0f) continue;
        float alpha = (float)++context->transition_cursor * (1.0f / 256.0f);
        for (unsigned int j = 0; j <= count; j++)
            context->gain[j] = rx3_dsp_lerp(context->from[j], context->target[j], alpha);
        float residual = context->gain[0];
        struct rx3_stereo mixed = {output[i].left * residual, output[i].right * residual};
        for (unsigned int j = 0; j < count; j++) {
            const Short2 *pcm = (const Short2 *)context->payloads[j].data + index;
            float gain = (context->gain[j + 1u] - residual) * (1.0f / 32768.0f);
            float scale = context->payloads[j].format == FORMAT_S16_GAIN ? context->payloads[j].pcm_gain : 1.0f;
            mixed.left += (float)pcm->left * scale * gain;
            mixed.right += (float)pcm->right * scale * gain;
        }
        output[i] = mixed;
        if (context->transition_cursor >= 256u)
            for (unsigned int j = 0; j <= count; j++) context->gain[j] = context->target[j];
    }
    if (i >= end) return;
    if (levels != context->kept.levels) stems_kept_prepare(context, levels);
    stems_mix_steady(&context->kept, position + (int)i, output + i, end - i);
}

#endif /* RX3_STEMS_AUDIO_H */
