from pathlib import Path
v=Path('../virtualkarting/prototype')
audio=(v/'native_audio.s').read_text()
audio=audio[:audio.index('; Called by JMP')]+audio[audio.index('native_audio_stop_effect:'):]
audio=audio.replace('snapshot_h10','h11').replace('live_hardware','custom_shadow')
audio=audio.replace('        move.w 6(a0),d2','''        move.w 6(a0),d2
        tst.l d7
        bne .raw
        tst.w pitch_out
        beq .raw
        move.w pitch_out,d2
.raw:''')
Path('native/audio2.s').write_text(audio)
music=(v/'native_music.s').read_text()
music=music[:music.index('session_sound_choose:')]+music[music.index('session_sound_update:'):]
music=music[:music.index('session_write_music_status:')]+music[music.index('        section music_workspace'):]
music=music.replace("include 'vendor/","include '../virtualkarting/vendor/").replace('snapshot_h9','h10')
Path('native/music2.s').write_text(music)
