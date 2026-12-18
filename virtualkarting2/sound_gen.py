from pathlib import Path
v=Path('../virtualkarting/prototype')
audio=(v/'native_audio.s').read_text()
audio=audio[:audio.index('; Called by JMP')]+audio[audio.index('native_audio_stop_effect:'):]
audio=audio.replace('snapshot_h10','h11').replace('live_hardware','custom_shadow')
audio=audio.replace('native_audio_update:', 'sfx_apply:')
a=audio.index('        move.l d7,d0',audio.index('.channel:'))
b=audio.index('        cmp.w #124,d2',a)
audio=audio[:a]+"""        lea sfx_current,a0
        move.l d7,d0
        cmp.l #3,d0
        bne .index
        subq.l #1,d0
.index:
        lea (a0,d0.l*4),a0
        moveq #0,d2
        move.w (a0),d2
"""+audio[b:]
audio=audio.replace('move.w 8(a0),d3','move.w 2(a0),d3')
a=audio.index('sfx_apply:')
b=audio.index('native_audio_stop_effect:')
apply=audio[a:b].replace('tst.b audio_effect_pending','tst.l sfx_current+12').replace('        clr.b audio_effect_pending\n','').replace('move.l audio_effect_table,a3','move.l sfx_current+12,a3')
audio=audio[:a]+apply+audio[b:]
Path('native/audio2.s').write_text(audio)
music=(v/'native_music.s').read_text()
music=music[:music.index('session_sound_choose:')]+music[music.index('session_sound_update:'):]
music=music[:music.index('session_write_music_status:')]+music[music.index('        section music_workspace'):]
music=music.replace("include 'vendor/","include '../virtualkarting/vendor/").replace('snapshot_h9','h10')
music=music.replace('bsr native_audio_open','bsr sfx_begin').replace('bsr native_audio_close','bsr sfx_end')
Path('native/music2.s').write_text(music)
